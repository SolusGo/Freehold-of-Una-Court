local M = TrentMummysBoy
local save = Modding.OpenSaveData()
local prefix = 'TRENT_MUMMYS_BOY_'
local active = {}
local watchUntil = tonumber(save.GetValue(prefix .. 'WATCH_UNTIL')) or -1
local durations = {M.Config.tableFeast, M.Config.feast}

function M.Read(owner, key)
    return tonumber(save.GetValue(prefix .. owner .. '_' .. key)) or 0
end

function M.Write(owner, key, value)
    save.SetValue(prefix .. owner .. '_' .. key, value)
end

local function Load(owner)
    if active[owner] then return active[owner] end
    local entries = {}
    local packed = save.GetValue(prefix .. owner .. '_FEAST_UNITS') or ''
    for id, born, expiry, duration in packed:gmatch('(%d+),(%d+),(%d+),(%d+);') do
        entries[tonumber(id)] = {born = tonumber(born), expiry = tonumber(expiry), duration = tonumber(duration)}
    end
    active[owner] = entries
    return entries
end

function M.SaveFeast(owner)
    local packed = {}
    for id, row in pairs(Load(owner)) do
        packed[#packed + 1] = ('%d,%d,%d,%d;'):format(id, row.born, row.expiry, row.duration)
    end
    table.sort(packed)
    save.SetValue(prefix .. owner .. '_FEAST_UNITS', table.concat(packed))
end

local function Promotion(duration)
    return duration == M.Config.tableFeast and M.shortPromotion or M.feastPromotion
end

local function Suppress(unit)
    -- Both commands go through the native command API. Cancel-all clears the
    -- native queue/path cache and stop-automation clears the automation flag.
    if unit:IsAutomated() then unit:DoCommand(CommandTypes.COMMAND_STOP_AUTOMATION, -1, -1) end
    unit:DoCommand(CommandTypes.COMMAND_CANCEL_ALL, -1, -1)
    unit:SetMoves(0)
end

function M.StartFeast(unit, duration, turn)
    local expiry = turn + duration
    local owner = unit:GetOwner()
    Load(owner)[unit:GetID()] = {born = unit:GetGameTurnCreated(), expiry = expiry, duration = duration}
    unit:SetHasPromotion(Promotion(duration), true)
    if expiry + M.Config.feast > watchUntil then
        watchUntil = expiry + M.Config.feast
        save.SetValue(prefix .. 'WATCH_UNTIL', watchUntil)
    end
    Suppress(unit)
end

local function Restricted(owner, id, unit)
    local turn = Game.GetGameTurn()
    if turn >= watchUntil then return false end
    local entries = active[owner]
    local row = entries and entries[id]
    local player = Players[owner]
    unit = unit or (player and player:GetUnitByID(id))
    if not unit then return false end
    if row and row.born == unit:GetGameTurnCreated() and unit:IsHasPromotion(Promotion(row.duration)) then
        return turn < row.expiry
    end
    -- The older possession scripts may copy native promotions by value. The
    -- native timestamp bounds a status copied by scripts without a convert hook.
    for _, duration in ipairs(durations) do
        local promotion = Promotion(duration)
        if unit:IsHasPromotion(promotion) and turn < unit:GetTurnPromotionGained(promotion) + duration then
            return true
        end
    end
    return false
end

function M.RefreshFeast(owner, player)
    local turn, entries = Game.GetGameTurn(), Load(owner)
    local dirty, expired = false, false
    for id, row in pairs(entries) do
        local unit = player and player:GetUnitByID(id)
        if not unit or unit:IsDead() or unit:IsDelayedDeath() or row.born ~= unit:GetGameTurnCreated() then
            entries[id], dirty = nil, true
        elseif turn >= row.expiry then
            unit:SetHasPromotion(Promotion(row.duration), false)
            entries[id], dirty, expired = nil, true, true
        elseif player:IsTurnActive() then
            Suppress(unit)
        end
    end
    if dirty then M.SaveFeast(owner) end
    if expired and player and M.Player(owner) then M.Notify(player, 'FINISHED', 'FINISHED_BODY') end
end

function M.ResetFeast()
    for owner = 0, (GameDefines.MAX_PLAYERS or (GameDefines.MAX_CIV_PLAYERS + 1)) - 1 do
        local player = Players[owner]
        if player then M.RefreshFeast(owner, player) end
    end
end

-- These hooks are TESTALL. The ranged-attack extension is TESTANY in v151
-- and cannot veto ordinary targets. Native isOutOfAttacks uses canMove();
-- zero movement covers that path, including Blitz and air strikes.
local function Deny(owner, id) return not Restricted(owner, id) end
GameEvents.CanStartMission.Add(function(owner, id, mission)
    return mission == MissionTypes.MISSION_SKIP or Deny(owner, id)
end)
GameEvents.CanDoCommand.Add(function(owner, id, command)
    return command == CommandTypes.COMMAND_CANCEL_ALL or command == CommandTypes.COMMAND_CANCEL
        or command == CommandTypes.COMMAND_STOP_AUTOMATION or Deny(owner, id)
end)
GameEvents.CanMoveInto.Add(function(owner, id, x, y)
    if Deny(owner, id) then return true end
    local unit = Players[owner]:GetUnitByID(id)
    -- CP uses this query to validate a unit's existing end-turn plot.
    return unit and unit:At(x, y) or false
end)
GameEvents.UnitCanPillage.Add(Deny)
GameEvents.CanHaveAnyUpgrade.Add(Deny)
GameEvents.PlayerCanDisbandUnit.Add(Deny)
GameEvents.PlayerCanGiftUnit.Add(function(owner, recipient, id) return Deny(owner, id) end)

GameEvents.UnitSetXY.Add(function(owner, id)
    local entries = active[owner]
    local player = Players[owner]
    local unit = entries and entries[id] and player:GetUnitByID(id)
    -- Forced displacement is native and remains possible. Keep the exact
    -- deadline and suppress further actions when the controller can act.
    if unit and player:IsTurnActive() and Restricted(owner, id, unit) then unit:SetMoves(0) end
end)
GameEvents.UnitConverted.Add(function(oldOwner, newOwner, oldID, newID)
    local entries = active[oldOwner]
    local row = entries and entries[oldID]
    local new = row and Players[newOwner]:GetUnitByID(newID)
    if not new or (oldOwner == newOwner and oldID == newID) then return end
    entries[oldID] = nil
    local turn = Game.GetGameTurn()
    if turn < row.expiry then
        M.StartFeast(new, row.duration, turn)
        Load(newOwner)[newID].expiry = row.expiry
    else
        new:SetHasPromotion(Promotion(row.duration), false)
    end
    M.SaveFeast(oldOwner)
    if newOwner ~= oldOwner then M.SaveFeast(newOwner) end
end)
GameEvents.UnitPrekill.Add(function(owner, id)
    local entries = active[owner]
    if entries and entries[id] then
        entries[id] = nil
        M.SaveFeast(owner)
    end
end)
