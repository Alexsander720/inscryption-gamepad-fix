// Вставляет вызов GamepadMenuNav.Tick() в конец GamepadInputHandler.ManagedUpdate (Assembly-CSharp).
//   AsmPatcher <Managed> <InscryptionGamepadNav.dll>   — пропатчить (оригинал в Assembly-CSharp.dll.gamepad_bak)
//   AsmPatcher <Managed> --restore                     — вернуть оригинал
using Mono.Cecil;
using Mono.Cecil.Cil;

var managed = args[0];
var asm = Path.Combine(managed, "Assembly-CSharp.dll");
var bak = asm + ".gamepad_bak";
var navTarget = Path.Combine(managed, "InscryptionGamepadNav.dll");

if (args[1] == "--restore")
{
    if (File.Exists(bak)) { File.Copy(bak, asm, true); File.Delete(bak); }
    if (File.Exists(navTarget)) File.Delete(navTarget);
    Console.WriteLine("восстановлено");
    return;
}

if (!File.Exists(bak)) File.Copy(asm, bak);
if (Path.GetFullPath(args[1]) != Path.GetFullPath(navTarget)) File.Copy(args[1], navTarget, true);

var resolver = new DefaultAssemblyResolver();
resolver.AddSearchDirectory(managed);
using var module = ModuleDefinition.ReadModule(bak, new ReaderParameters { AssemblyResolver = resolver });
using var nav = ModuleDefinition.ReadModule(navTarget, new ReaderParameters { AssemblyResolver = resolver });

var tick = nav.GetType("GamepadMenuNav").Methods.Single(m => m.Name == "Tick");
var handler = module.GetType("DiskCardGame.GamepadInputHandler") ?? throw new Exception("GamepadInputHandler не найден");
var update = handler.Methods.Single(m => m.Name == "ManagedUpdate");
var tickRef = module.ImportReference(tick);

var il = update.Body.GetILProcessor();
var rets = update.Body.Instructions.Where(i => i.OpCode == OpCodes.Ret).ToList();
foreach (var ret in rets)
{
    // call вставляем перед ret, а переходы, что вели на ret, переводим на call
    var call = il.Create(OpCodes.Call, tickRef);
    foreach (var ins in update.Body.Instructions.Where(i => i.Operand == ret).ToList()) ins.Operand = call;
    il.InsertBefore(ret, call);
}
module.Write(asm);
Console.WriteLine($"пропатчено: вызовов {rets.Count}, ссылка на {tickRef.DeclaringType.Scope.Name}");
