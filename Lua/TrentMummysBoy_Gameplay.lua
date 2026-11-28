if TrentMummysBoy then return end
TrentMummysBoy = {}
local M = TrentMummysBoy
include('TrentMummysBoy_Config.lua')
if not (M.civilization and M.diningTable and M.feastPromotion and M.shortPromotion) then return end
include('TrentMummysBoy_Recall.lua')
include('TrentMummysBoy_Feast.lua')
include('TrentMummysBoy_AI.lua')

local activating, evaluated = {}, {}

local function Status(id)
    local player = M.Player(id)
    if not player then return end
    local turn, capital = Game.GetGameTurn(), player:GetCapitalCity()
    if capital and (capital:GetOwner() ~= id or not capital:Plot()) then capital = nil end
    return player, capital, math.max(0, M.Read(id, 'NEXT_DINNER') - turn), turn
end

function M.Activate(id, units, plan, candidates)
    local player, capital, remaining, turn = Status(id)
    if not player or not capital or remaining > 0 or activating[id] or not player:IsTurnActive() then return false end
    activating[id] = true
    local duration = M.Duration(capital)
    units = units or M.Snapshot(player)
    local count = 0
    if #units > 0 then
        if not plan then plan, candidates = M.Plan(player, capital, units) end
        count = M.Recall(player, units, plan, candidates, duration, turn)
    end
    if count > 0 then
        local nextDinner = turn + M.Cooldown()
        M.Write(id, 'NEXT_DINNER', nextDinner)
        M.SaveFeast(id)
        M.Notify(player, 'SERVED', 'RESULT', capital:Plot(), count, #units - count, duration)
        M.Debug(('player %d turn %d at %s: eligible=%d recalled=%d skipped=%d feast=%d next=%d')
            :format(id, turn, capital:GetName(), #units, count, #units - count, duration, nextDinner))
    else
        M.Debug(('player %d turn %d at %s: none of %d eligible units recalled'):format(id, turn, capital:GetName(), #units))
    end
    activating[id] = nil
    LuaEvents.TrentMummysBoyChanged()
    return count > 0
end

local function Human(id, player)
    return player and player:IsHuman() and id == Game.GetActivePlayer()
end

LuaEvents.TrentMummysBoyQuery.Add(function(id, result)
    local player, capital, remaining = Status(id)
    if not Human(id, player) then return end
    result.visible = true
    result.remaining = remaining
    result.capital = capital and capital:GetID()
    result.duration = capital and M.Duration(capital) or M.Config.feast
    result.cooldown = M.Cooldown()
    result.ready = capital ~= nil and player:IsTurnActive() and remaining == 0 and not activating[id]
    if not capital then result.reason = 'NO_CAPITAL'
    elseif not player:IsTurnActive() then result.reason = 'NO_TURN' end
end)

LuaEvents.TrentMummysBoyRequest.Add(function(id, capitalID, duration, result)
    local player, capital, remaining = Status(id)
    if not Human(id, player) then return end
    -- If the player changed capitals or finished a Dining Table during the
    -- confirmation, get a fresh confirmation for the displayed duration.
    if capital and remaining == 0 and player:IsTurnActive() then
        if capital:GetID() ~= capitalID or M.Duration(capital) ~= duration then result.confirmAgain = true
        else result.success = M.Activate(id) end
    end
end)

GameEvents.PlayerDoTurn.Add(function(id)
    local raw = Players[id]
    if raw then M.RefreshFeast(id, raw) end
    local player, capital, remaining, turn = Status(id)
    if not player or player:IsHuman() or not capital or remaining > 0 or evaluated[id] == turn then return end
    evaluated[id] = turn
    M.Consider(player, capital, turn)
end)

Events.LoadScreenClose.Add(function()
    M.ResetFeast()
    LuaEvents.TrentMummysBoyChanged()
end)
