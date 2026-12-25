/* Two truck stops joined by a straight road and by a staircase road. The staircase keeps lorries turning,
 * which is the only time the game shows the N, E, S and W sprites. */
class SlopYard extends AIController {
	function Start();
	function Parade(depot, fleet);
}

/* One of every model of a generation (1 to 3), or every bus (4). Without orders they just drive around. */
function SlopYard::Parade(depot, fleet)
{
	/* Road vehicles start at engine 116: four buses, then three generations for each cargo. */
	local engines = [];
	local all = AIEngineList(AIVehicle.VT_ROAD);
	all.Sort(AIList.SORT_BY_ITEM, true);
	foreach (e, _ in all) {
		if (fleet == 4 ? e < 120 : e >= 120 && (e - 120) % 3 == fleet - 1) engines.append(e);
	}
	foreach (e in engines) AILog.Info(AIEngine.GetName(e));
	local count = engines.len() == 0 ? 0 : max(18, engines.len());
	for (local n = 0; n < count; n++) {
		local v = AIVehicle.BuildVehicle(depot, engines[n % engines.len()]);
		if (!AIVehicle.IsValidVehicle(v)) { AILog.Error("vehicle: " + AIError.GetLastErrorString()); continue; }
		AIVehicle.StartStopVehicle(v);
		this.Sleep(25);
	}
	AILog.Info("parade ready");
	while (true) this.Sleep(1000);
}

function SlopYard::Start()
{
	AICompany.SetPrimaryLiveryColour(AICompany.LS_DEFAULT, this.GetSetting("colour"));
	AICompany.SetLoanAmount(AICompany.GetMaxLoanAmount());
	AIRoad.SetCurrentRoadType(AIRoad.ROADTYPE_ROAD);
	local ox = 28, oy = 28; // the game opens on the middle of the 64x64 map
	local at = function (x, y) : (ox, oy) { return AIMap.GetTileIndex(ox + x, oy + y); };
	local road = function (a, b) { if (!AIRoad.BuildRoad(a, b)) AILog.Info("road: " + AIError.GetLastErrorString()); };

	for (local x = -5; x < 11; x++) for (local y = -3; y < 15; y++) AITile.DemolishTile(at(x, y));
	/* Staircase from (0,0) to (7,7), one tile per step. */
	for (local i = 0; i < 7; i++) {
		road(at(i, i), at(i + 1, i));
		road(at(i + 1, i), at(i + 1, i + 1));
	}
	/* Square round it, so that there are long straights both ways. */
	road(at(0, 0), at(0, 7));
	road(at(0, 7), at(7, 7));
	/* A stop on each long straight, and one beyond each end of the staircase. */
	AIRoad.BuildDriveThroughRoadStation(at(0, 4), at(0, 5), AIRoad.ROADVEHTYPE_TRUCK, AIStation.STATION_NEW);
	AIRoad.BuildDriveThroughRoadStation(at(4, 7), at(5, 7), AIRoad.ROADVEHTYPE_TRUCK, AIStation.STATION_NEW);
	road(at(7, 7), at(9, 7));
	road(at(0, 0), at(-2, 0));
	AIRoad.BuildDriveThroughRoadStation(at(8, 7), at(9, 7), AIRoad.ROADVEHTYPE_TRUCK, AIStation.STATION_NEW);
	AIRoad.BuildDriveThroughRoadStation(at(-1, 0), at(-2, 0), AIRoad.ROADVEHTYPE_TRUCK, AIStation.STATION_NEW);
	/* A second staircase, along the other diagonal, with a stop at its end. */
	for (local i = 0; i < 4; i++) {
		road(at(-i, 7 + i), at(-i, 8 + i));
		road(at(-i, 8 + i), at(-i - 1, 8 + i));
	}
	road(at(-4, 11), at(-4, 13));
	AIRoad.BuildDriveThroughRoadStation(at(-4, 12), at(-4, 13), AIRoad.ROADVEHTYPE_TRUCK, AIStation.STATION_NEW);
	AIRoad.BuildRoadDepot(at(1, 6), at(0, 6));
	road(at(1, 6), at(0, 6));

	local fleet = this.GetSetting("fleet");
	if (fleet > 0) {
		this.Parade(at(1, 6), fleet);
		return;
	}
	local names = ["Uhl Coal", "Balogh Coal"];
	local engines = [];
	foreach (name in names) {
		foreach (e, _ in AIEngineList(AIVehicle.VT_ROAD)) {
			if (AIEngine.GetName(e).find(name) != null) engines.append(e);
		}
	}
	AILog.Info("engines found: " + engines.len());
	foreach (e in engines) AILog.Info(AIEngine.GetName(e));
	local stops = [at(-1, 0), at(8, 7), at(-4, 12), at(4, 7), at(-1, 0), at(-4, 12), at(0, 4)];
	for (local n = 0; n < 20; n++) {
		local v = AIVehicle.BuildVehicle(at(1, 6), engines[n % 4 == 3 ? engines.len() - 1 : 0]);
		if (!AIVehicle.IsValidVehicle(v)) { AILog.Error("vehicle: " + AIError.GetLastErrorString()); continue; }
		foreach (s in stops) AIOrder.AppendOrder(v, s, AIOrder.OF_NONE);
		AIOrder.SkipToOrder(v, n % stops.len());
		AIVehicle.StartStopVehicle(v);
		this.Sleep(25);
	}
	local list = AIVehicleList();
	list.Valuate(AIVehicle.IsInDepot);
	list.KeepValue(0);
	AILog.Info("yard ready, lorries on the road: " + list.Count());
	while (true) this.Sleep(1000);
}
