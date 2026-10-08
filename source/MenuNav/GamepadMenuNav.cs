using System;
using System.Collections.Generic;
using System.Reflection;
using DiskCardGame;
using GBC;
using Rewired;
using UnityEngine;

/// <summary>
/// Геймпад там, где у игры нет консольной сетки (GamepadGridControl): меню «Мода Кейси», главное меню,
/// пауза, выбор тотема, предметы в хижине и т.п. Вызывается каждый кадр из GamepadInputHandler.ManagedUpdate
/// (вызов вставляет AsmPatcher).
///   крестовина — ближайший пункт в эту сторону (если крестовина не занята ходьбой/доской);
///   LB / RB    — предыдущий / следующий пункт на экране (всегда);
///   A          — нажать (это делает сама игра: курсор стоит на пункте);
///   B          — «Назад» в меню мода.
/// Курсор ставится туда, где его собственный луч попадает в пункт, — работает и для 3D, и для 2D-курсора.
/// </summary>
public static class GamepadMenuNav
{
	private struct Candidate
	{
		public MainInputInteractable Item;
		public Vector2 Screen;
		public Vector3 CursorPos;
	}

	private const BindingFlags Inst = BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic;
	private const BindingFlags Stat = BindingFlags.Static | BindingFlags.Public | BindingFlags.NonPublic;

	private static readonly FieldInfo ActiveGridField = typeof(GamepadGridControl).GetField("activeControl", Stat);
	private static readonly FieldInfo RayCameraField = typeof(InteractionCursor).GetField("rayCamera", Inst);
	private static readonly FieldInfo ExcludedLayersField = typeof(InteractionCursor).GetField("excludedLayers", Inst);
	private static readonly FieldInfo MainCursorField = typeof(InteractionCursor).GetField("mainCursor", Inst);
	private static readonly PropertyInfo MarkerHiddenProp = typeof(ChessboardPlayerMarker).GetProperty("Hidden", Inst);
	private static readonly FieldInfo HighlightStateField = typeof(HighlightedInteractable).GetField("currentState", Inst);
	private static readonly PropertyInfo PauseCursorProp = typeof(PauseMenu).GetProperty("ActivePauseCursor", Inst);
	private static readonly MethodInfo RaycastMethod = typeof(InteractionCursor)
		.GetMethod("RaycastForInteractable", Inst)?.MakeGenericMethod(typeof(MainInputInteractable));

	private static readonly List<Candidate> Candidates = new List<Candidate>();
	private static MainInputInteractable selected;
	private static GamepadGridControl suspendedGrid;
	private static bool wasSuspended;
	private static InteractionCursor lastCursor;
	private static InteractionCursor shownCursor;
	private static bool showCursor;
	private static bool hookedRender;
	private static float nextIdleScan;
	private static float nextLookup;
	private static FirstPersonController firstPerson;
	private static ChessboardPlayerMarker chessMarker;
	private static PlayerMovementController gbcWalker;
	private static OverworldPlayerController gbcOverworld;
	private static AscensionMenuScreens ascension;
	private static bool loggedStart;
	private static int errorsLogged;
	private static string lastMode = "";

	public static void Tick()
	{
		try
		{
			TickInner();
		}
		catch (Exception e)
		{
			showCursor = false;
			if (errorsLogged < 3)
			{
				errorsLogged++;
				Debug.LogError("[GamepadNav] " + e);
			}
		}
	}

	private static void TickInner()
	{
		if (!loggedStart)
		{
			loggedStart = true;
			Debug.Log("[GamepadNav] loaded; reflection ok=" + (ActiveGridField != null && RayCameraField != null &&
				ExcludedLayersField != null && MainCursorField != null && PauseCursorProp != null && RaycastMethod != null));
		}
		if (!hookedRender)
		{
			hookedRender = true;
			Camera.onPreCull = (Camera.CameraCallback)Delegate.Combine(Camera.onPreCull, new Camera.CameraCallback(OnPreCull));
		}
		showCursor = false;

		GamepadInputHandler handler = Singleton<GamepadInputHandler>.Instance;
		if (handler == null || !handler.GamepadMode)
		{
			selected = null;
			SetMode("mouse");
			return;
		}
		InteractionCursor cursor = ActiveCursor();
		if (cursor == null || !cursor.gameObject.activeInHierarchy)
		{
			selected = null;
			SetMode("no cursor");
			return;
		}
		if (InputButtons.GetButtonDown(Button.AltSelect) && cursor.CurrentAltInteractable == null)
		{
			InspectSelected(cursor.CurrentInteractable ?? selected);
		}
		if (suspendedGrid != null)
		{
			// сетку игры мы заглушили, чтобы она не возвращала курсор на руку; крестовина — отдаём её обратно
			if (InputButtons.GetButtonDown(Button.DirUp) || InputButtons.GetButtonDown(Button.DirDown) ||
				InputButtons.GetButtonDown(Button.DirLeft) || InputButtons.GetButtonDown(Button.DirRight))
			{
				suspendedGrid.enabled = true;
				suspendedGrid = null;
				selected = null;
				SetMode("grid");
				return;
			}
		}
		else if (suspendedGrid == null && wasSuspended)
		{
			wasSuspended = false; // сетка уничтожена (смена вида/сцены)
		}
		bool gridActive = GridHandlesInput();
		if (gridActive)
		{
			// крестовиной водит сетка игры; LB/RB остаются у нас — чтобы дотянуться до того, чего в сетке нет (перо, предметы)
			bool glb, grb;
			ReadShoulders(out glb, out grb);
			if (!glb && !grb)
			{
				selected = null;
				SetMode("grid");
				return;
			}
			GamepadGridControl grid = ActiveGridField?.GetValue(null) as GamepadGridControl;
			if (grid != null)
			{
				grid.enabled = false; // иначе она каждый кадр возвращает курсор на свой пункт
				suspendedGrid = grid;
				wasSuspended = true;
				Debug.Log("[GamepadNav] grid suspended: " + grid.name);
			}
		}
		if (cursor != lastCursor)
		{
			lastCursor = cursor;
			selected = null;
		}
		RefreshLookups();
		bool dpadFree = !DpadTakenByGame() && !gridActive && suspendedGrid == null;
		SetMode(dpadFree ? "dpad" : "shoulders");

		if (ascension != null && ascension.isActiveAndEnabled && InputButtons.GetButtonDown(Button.Cancel))
		{
			PressAscensionBack();
		}

		Vector2 dir = Vector2.zero;
		if (dpadFree)
		{
			if (InputButtons.GetButtonRepeating(Button.DirUp)) dir = Vector2.up;
			else if (InputButtons.GetButtonRepeating(Button.DirDown)) dir = Vector2.down;
			else if (InputButtons.GetButtonRepeating(Button.DirLeft)) dir = Vector2.left;
			else if (InputButtons.GetButtonRepeating(Button.DirRight)) dir = Vector2.right;
		}
		int cycle = 0;
		bool lb, rb;
		ReadShoulders(out lb, out rb);
		if (lb) cycle = -1;
		else if (rb) cycle = 1;

		MainInputInteractable current = cursor.CurrentInteractable;
		if (dir != Vector2.zero || cycle != 0)
		{
			Scan(cursor, diag: true);
			Candidate from;
			bool haveFrom = Find(current ?? selected, out from);
			Candidate target;
			bool ok;
			if (cycle != 0)
			{
				ok = haveFrom ? PickCycled(from, cycle, out target) : PickDefault(dpadFree, out target);
			}
			else
			{
				ok = haveFrom ? PickInDirection(from, dir, out target) : PickDefault(dpadFree, out target);
			}
			if (ok)
			{
				MoveTo(cursor, target);
				Debug.Log("[GamepadNav] -> " + target.Item.name);
			}
		}
		else if (current == null && Time.unscaledTime >= nextIdleScan)
		{
			// курсор ни на чём (вход в режим геймпада, смена экрана, шаг/поворот) — встать на пункт
			nextIdleScan = Time.unscaledTime + 0.2f;
			Scan(cursor);
			Candidate target;
			if (Find(selected, out target) || PickDefault(dpadFree, out target))
			{
				MoveTo(cursor, target);
			}
		}
		showCursor = cursor.CurrentInteractable != null || selected != null;
		shownCursor = cursor;
	}

	private static Transform inspectOwner;
	private static int inspectIndex;

	/// <summary>X на карте: игра реагирует только на крошечные значки способностей/статов — жмём их за игрока.</summary>
	private static void InspectSelected(MainInputInteractable item)
	{
		if (item == null)
		{
			Debug.Log("[GamepadNav] inspect: nothing selected");
			return;
		}
		Transform root = item.transform;
		PlayableCard playable = item.GetComponentInParent<PlayableCard>();
		if (playable != null) root = playable.transform;
		var icons = new List<AlternateInputInteractable>();
		foreach (AlternateInputInteractable alt in root.GetComponentsInChildren<AlternateInputInteractable>())
		{
			AbilityIconInteractable ability = alt as AbilityIconInteractable;
			if (alt.gameObject.activeInHierarchy && (alt.Enabled || (ability != null && ability.AbilityAssigned))) icons.Add(alt);
		}
		if (icons.Count == 0)
		{
			Debug.Log("[GamepadNav] inspect: no icons on " + root.name);
			return;
		}
		// способности раньше статов, дальше по кругу при повторных нажатиях
		icons.Sort((a, b) => (a is AbilityIconInteractable ? 0 : 1).CompareTo(b is AbilityIconInteractable ? 0 : 1));
		inspectIndex = inspectOwner == root ? (inspectIndex + 1) % icons.Count : 0;
		inspectOwner = root;
		AlternateInputInteractable pick = icons[inspectIndex];
		Debug.Log("[GamepadNav] inspect " + pick.name + ":" + pick.GetType().Name + " (" + (inspectIndex + 1) + "/" + icons.Count + ")");
		pick.AlternateSelectStart();
		pick.AlternateSelectEnd();
	}

	private static void SetMode(string mode)
	{
		if (mode != lastMode)
		{
			lastMode = mode;
			Debug.Log("[GamepadNav] mode: " + mode);
		}
	}

	private static InteractionCursor ActiveCursor()
	{
		PauseMenu pause = PauseMenu.instance;
		if (pause != null && pause.Paused)
		{
			return PauseCursorProp?.GetValue(pause, null) as InteractionCursor;
		}
		return Singleton<InteractionCursor>.Instance;
	}

	private static void RefreshLookups()
	{
		if (Time.unscaledTime < nextLookup)
		{
			return;
		}
		nextLookup = Time.unscaledTime + 0.5f;
		firstPerson = UnityEngine.Object.FindObjectOfType<FirstPersonController>();
		chessMarker = UnityEngine.Object.FindObjectOfType<ChessboardPlayerMarker>();
		gbcWalker = UnityEngine.Object.FindObjectOfType<PlayerMovementController>();
		gbcOverworld = UnityEngine.Object.FindObjectOfType<OverworldPlayerController>();
		ascension = UnityEngine.Object.FindObjectOfType<AscensionMenuScreens>();
	}

	/// <summary>Крестовину сейчас читает сама игра: ходьба по хижине, шахматная доска, ходьба в Акте 2.</summary>
	private static bool DpadTakenByGame()
	{
		PauseMenu pause = PauseMenu.instance;
		if (pause != null && pause.Paused)
		{
			return false;
		}
		if (firstPerson != null && firstPerson.isActiveAndEnabled && !firstPerson.MoveLocked)
		{
			return true;
		}
		if (chessMarker != null && chessMarker.isActiveAndEnabled && !(MarkerHiddenProp != null && (bool)MarkerHiddenProp.GetValue(chessMarker, null)))
		{
			return true;
		}
		if (gbcWalker != null && gbcWalker.isActiveAndEnabled)
		{
			return true;
		}
		return gbcOverworld != null && gbcOverworld.isActiveAndEnabled;
	}

	private static void ReadShoulders(out bool lb, out bool rb)
	{
		lb = rb = false;
		Player player = ReInput.players.GetPlayer(0);
		foreach (Joystick joystick in player.controllers.Joysticks)
		{
			IGamepadTemplate pad = joystick.GetTemplate<IGamepadTemplate>();
			if (pad == null) continue;
			lb |= pad.leftShoulder1.justPressed;
			rb |= pad.rightShoulder1.justPressed;
		}
	}

	/// <summary>Активная консольная сетка с живыми пунктами — экран уже управляется крестовиной.</summary>
	private static bool GridHandlesInput()
	{
		PauseMenu pause = PauseMenu.instance;
		if (pause != null && pause.Paused)
		{
			return false; // на паузе сетки стола/руки не обновляются (UpdateWhenPaused = false), хоть и «активны»
		}
		GamepadGridControl grid = ActiveGridField?.GetValue(null) as GamepadGridControl;
		if (grid == null || !grid.isActiveAndEnabled || grid.Rows == null)
		{
			return false;
		}
		foreach (GamepadGridControl.Row row in grid.Rows)
		{
			if (row != null && !row.Empty)
			{
				return true;
			}
		}
		return false;
	}

	// точки внутри экранного прямоугольника объекта: центр, затем всё шире
	private static readonly Vector2[] SamplePoints =
	{
		new Vector2(0.5f, 0.5f), new Vector2(0.35f, 0.5f), new Vector2(0.65f, 0.5f), new Vector2(0.5f, 0.35f), new Vector2(0.5f, 0.65f),
		new Vector2(0.3f, 0.3f), new Vector2(0.7f, 0.3f), new Vector2(0.3f, 0.7f), new Vector2(0.7f, 0.7f),
		new Vector2(0.15f, 0.5f), new Vector2(0.85f, 0.5f), new Vector2(0.5f, 0.15f), new Vector2(0.5f, 0.85f)
	};

	private static readonly Vector3[] Corners = new Vector3[8];

	private static void Scan(InteractionCursor cursor, bool diag = false)
	{
		Candidates.Clear();
		Camera rayCamera = RayCameraField?.GetValue(cursor) as Camera;
		List<string> excluded = ExcludedLayersField?.GetValue(cursor) as List<string>;
		if (rayCamera == null || excluded == null || RaycastMethod == null)
		{
			return;
		}
		int mask = ~LayerMask.GetMask(excluded.ToArray());
		Camera main = Camera.main;
		List<string> rejected = diag ? new List<string>() : null;
		foreach (MainInputInteractable item in UnityEngine.Object.FindObjectsOfType<MainInputInteractable>())
		{
			if (item == null || !item.gameObject.activeInHierarchy)
			{
				continue;
			}
			if (!Usable(item))
			{
				continue;
			}
			Bounds bounds;
			Camera projector;
			Collider2D c2 = item.GetComponent<Collider2D>();
			if (c2 != null)
			{
				if (!c2.enabled) continue;
				bounds = c2.bounds;
				projector = rayCamera;
			}
			else
			{
				Collider c3 = item.GetComponent<Collider>();
				if (c3 == null || !c3.enabled || main == null) continue;
				bounds = c3.bounds;
				projector = main;
			}
			Rect rect;
			if (!ScreenRect(projector, bounds, out rect))
			{
				continue; // позади камеры или вне экрана
			}
			if (cursor.InteractionDisabled && !cursor.DisabledInteractionExceptions.Contains(item))
			{
				rejected?.Add(item.name + ": interaction disabled");
				continue;
			}
			bool found = false;
			string blocker = "nothing";
			foreach (Vector2 k in SamplePoints)
			{
				Vector2 screen = new Vector2(rect.xMin + rect.width * k.x, rect.yMin + rect.height * k.y);
				Vector2 world = rayCamera.ScreenToWorldPoint(new Vector3(screen.x, screen.y, 0f));
				Vector3 cursorPos = new Vector3(world.x, world.y, rayCamera.nearClipPlane);
				// только то, во что курсор реально попадёт (не перекрыто, на нужной камере)
				MainInputInteractable hit = RaycastMethod.Invoke(cursor, new object[] { mask, cursorPos }) as MainInputInteractable;
				if (hit != null && hit.transform == item.transform)
				{
					Candidates.Add(new Candidate { Item = item, Screen = screen, CursorPos = cursorPos });
					found = true;
					break;
				}
				if (hit != null) blocker = hit.name;
			}
			if (!found)
			{
				rejected?.Add(item.name + " (" + item.GetType().Name + "): covered by " + blocker);
			}
		}
		if (diag)
		{
			List<string> names = Candidates.ConvertAll(c => c.Item.name + ":" + c.Item.GetType().Name);
			Debug.Log("[GamepadNav] scan: " + Candidates.Count + " ok [" + string.Join(", ", names.ToArray()) + "]; rejected " + rejected.Count +
				(rejected.Count > 0 ? ":\n  " + string.Join("\n  ", rejected.GetRange(0, Math.Min(25, rejected.Count)).ToArray()) : ""));
		}
	}

	/// <summary>Отсекаем то, на что сейчас нажать нельзя или незачем (иначе курсор цепляется за «невидимые точки»).</summary>
	private static bool Usable(MainInputInteractable item)
	{
		if (item is BoneTokenInteractable || item is MushroomInteractable)
		{
			return false; // украшения: фишки костей подпрыгивают, грибы качаются
		}
		if (item is AscensionMenuInteractable && item.CursorType == CursorType.Default)
		{
			return false; // некликабельные надписи меню мода
		}
		if (item is CombatBell3D && item.CursorType == CursorType.Default)
		{
			return false; // колокол сейчас бить нельзя
		}
		if (item is HighlightedInteractable && HighlightStateField != null)
		{
			var state = (HighlightedInteractable.State)HighlightStateField.GetValue(item);
			if (state == HighlightedInteractable.State.Hidden || state == HighlightedInteractable.State.NonInteractable)
			{
				return false;
			}
		}
		CabinInteractable cabin = item as CabinInteractable;
		if (cabin != null && firstPerson != null)
		{
			try
			{
				if (!cabin.PrerequisitesMet)
				{
					return false; // предмет хижины недоступен с этого места/направления (или сидим за столом)
				}
			}
			catch (Exception)
			{
			}
		}
		return true;
	}

	/// <summary>Экранный прямоугольник объекта, обрезанный по экрану.</summary>
	private static bool ScreenRect(Camera cam, Bounds b, out Rect rect)
	{
		rect = default;
		Vector3 c = b.center, e = b.extents;
		int n = 0;
		for (int i = 0; i < 8; i++)
		{
			Vector3 corner = c + new Vector3((i & 1) == 0 ? -e.x : e.x, (i & 2) == 0 ? -e.y : e.y, (i & 4) == 0 ? -e.z : e.z);
			Vector3 sp = cam.WorldToScreenPoint(corner);
			if (sp.z > 0f) Corners[n++] = sp;
		}
		if (n == 0) return false;
		float xMin = float.MaxValue, yMin = float.MaxValue, xMax = float.MinValue, yMax = float.MinValue;
		for (int i = 0; i < n; i++)
		{
			xMin = Mathf.Min(xMin, Corners[i].x); xMax = Mathf.Max(xMax, Corners[i].x);
			yMin = Mathf.Min(yMin, Corners[i].y); yMax = Mathf.Max(yMax, Corners[i].y);
		}
		xMin = Mathf.Max(xMin, 1f); yMin = Mathf.Max(yMin, 1f);
		xMax = Mathf.Min(xMax, Screen.width - 1f); yMax = Mathf.Min(yMax, Screen.height - 1f);
		if (xMax <= xMin || yMax <= yMin) return false;
		rect = Rect.MinMaxRect(xMin, yMin, xMax, yMax);
		return true;
	}

	private static bool Find(MainInputInteractable item, out Candidate found)
	{
		found = default;
		if (item == null)
		{
			return false;
		}
		foreach (Candidate c in Candidates)
		{
			if (c.Item == item)
			{
				found = c;
				return true;
			}
		}
		return false;
	}

	/// <summary>Меню — первый пункт (сверху, слева); ходьба — ближайший к центру экрана.</summary>
	private static bool PickDefault(bool menuOrder, out Candidate best)
	{
		best = default;
		bool any = false;
		Vector2 center = new Vector2(Screen.width / 2f, Screen.height / 2f);
		foreach (Candidate c in Candidates)
		{
			bool better;
			if (!any) better = true;
			else if (menuOrder) better = c.Screen.y > best.Screen.y + 4f || (Mathf.Abs(c.Screen.y - best.Screen.y) <= 4f && c.Screen.x < best.Screen.x);
			else better = (c.Screen - center).sqrMagnitude < (best.Screen - center).sqrMagnitude;
			if (better)
			{
				best = c;
				any = true;
			}
		}
		return any;
	}

	private static bool PickInDirection(Candidate from, Vector2 dir, out Candidate best)
	{
		best = default;
		float bestScore = float.MaxValue;
		Vector2 perpAxis = new Vector2(dir.y, -dir.x);
		foreach (Candidate c in Candidates)
		{
			if (c.Item == from.Item) continue;
			Vector2 v = c.Screen - from.Screen;
			float along = Vector2.Dot(v, dir);
			if (along <= 4f) continue;
			float score = along + 2.5f * Mathf.Abs(Vector2.Dot(v, perpAxis));
			if (score < bestScore)
			{
				bestScore = score;
				best = c;
			}
		}
		if (bestScore < float.MaxValue)
		{
			return true;
		}
		// по кругу: самый дальний в обратную сторону на той же линии
		foreach (Candidate c in Candidates)
		{
			if (c.Item == from.Item) continue;
			Vector2 v = c.Screen - from.Screen;
			float along = Vector2.Dot(v, dir);
			if (along >= -4f) continue;
			float score = 2.5f * Mathf.Abs(Vector2.Dot(v, perpAxis)) - Mathf.Abs(along) * 0.01f;
			if (score < bestScore)
			{
				bestScore = score;
				best = c;
			}
		}
		return bestScore < float.MaxValue;
	}

	/// <summary>LB/RB: по порядку чтения (слева направо, сверху вниз), по кругу.</summary>
	private static bool PickCycled(Candidate from, int step, out Candidate best)
	{
		best = default;
		if (Candidates.Count < 2)
		{
			return false;
		}
		Candidates.Sort((a, b) =>
		{
			if (Mathf.Abs(a.Screen.x - b.Screen.x) > 4f) return a.Screen.x.CompareTo(b.Screen.x);
			return b.Screen.y.CompareTo(a.Screen.y);
		});
		int index = Candidates.FindIndex(c => c.Item == from.Item);
		index = (index + step + Candidates.Count) % Candidates.Count;
		best = Candidates[index];
		return true;
	}

	private static void MoveTo(InteractionCursor cursor, Candidate target)
	{
		cursor.transform.position = target.CursorPos;
		selected = target.Item;
	}

	/// <summary>Игра прячет курсор в режиме геймпада; пока курсор ведём мы — показываем, что выбрано.</summary>
	private static void OnPreCull(Camera cam)
	{
		if (!showCursor || shownCursor == null || MainCursorField == null)
		{
			return;
		}
		SpriteRenderer sprite = MainCursorField.GetValue(shownCursor) as SpriteRenderer;
		if (sprite != null && !sprite.enabled)
		{
			sprite.enabled = true;
		}
	}

	private static void PressAscensionBack()
	{
		foreach (AscensionMenuBackButton back in UnityEngine.Object.FindObjectsOfType<AscensionMenuBackButton>())
		{
			Collider2D col = back.GetComponent<Collider2D>();
			if (back.gameObject.activeInHierarchy && col != null && col.enabled)
			{
				back.CursorSelectStart();
				back.CursorSelectEnd();
				return;
			}
		}
	}
}
