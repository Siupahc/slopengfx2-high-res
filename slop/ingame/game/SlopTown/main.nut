class SlopTown extends GSController {
	function Start();
}

function SlopTown::Start()
{
	local size = this.GetSetting("houses");
	if (size > 0) {
		foreach (name, _ in GSTown) if (name.find("House") != null || name.find("Town") != null) GSLog.Info(name);
		if (!GSTown.FoundTown(GSMap.GetTileIndex(32, 32), GSTown.TOWN_SIZE_LARGE, true, GSTown.ROAD_LAYOUT_3x3, null)) GSLog.Error(GSError.GetLastErrorString());
		foreach (t, _ in GSTownList()) {
			if (GSMap.DistanceManhattan(GSTown.GetLocation(t), GSMap.GetTileIndex(32, 32)) > 3) continue;
			for (local n = 0; n < size; n++) GSTown.ExpandTown(t, 1);
			GSLog.Info("houses: " + GSTown.GetHouseCount(t));
		}
	}
	while (true) this.Sleep(1000);
}
