local M = TrentMummysBoy
local LAND, SEA, AIR = DomainTypes.DOMAIN_LAND, DomainTypes.DOMAIN_SEA, DomainTypes.DOMAIN_AIR
local camp = GameInfoTypes.IMPROVEMENT_BARBARIAN_CAMP
local airBuildings, airPolicies = {}, {}
for row in GameInfo.Buildings() do
    if (row.AirModifier or 0) ~= 0 or (row.AirModifierGlobal or 0) ~= 0 then
        airBuildings[#airBuildings + 1] = row
    end
end
for row in GameInfo.Policies() do
    if (row.MaxAirUnitsChangeGlobal or 0) ~= 0 then airPolicies[#airPolicies + 1] = row end
end

function M.Eligible(unit)
    if not unit or unit:IsDead() or unit:IsDelayedDeath() or unit:IsBusy() or not unit:GetPlot()
        or unit:IsTrade() or unit:IsCargo() or unit:HasCargo() then return false end
    local domain = unit:GetDomainType()
    return domain == LAND or domain == SEA or (domain == AIR and unit:IsImmobile())
end

function M.Snapshot(player)
    local units = {}
    for unit in player:Units() do
        if M.Eligible(unit) then
            local domain, rank = unit:GetDomainType(), 3
            if domain == AIR then rank = 5
            elseif domain == SEA then rank = 4
            elseif unit:IsCombatUnit() then rank = unit:IsCanDefend() and not unit:IsRanged() and 1 or 2 end
            units[#units + 1] = {id = unit:GetID(), rank = rank}
        end
    end
    table.sort(units, function(a, b)
        if a.rank ~= b.rank then return a.rank < b.rank end
        return a.id < b.id
    end)
    return units
end

-- One breadth-first walk, including wrapped maps. Plot indices break ties.
function M.Area(plot, radius)
    local queue, seen = {{plot = plot, distance = 0, index = plot:GetPlotIndex()}}, {[plot:GetPlotIndex()] = true}
    local head = 1
    while head <= #queue do
        local slot = queue[head]
        if slot.distance < radius then
            for direction = 0, 5 do
                local adjacent = Map.PlotDirection(slot.plot:GetX(), slot.plot:GetY(), direction)
                if adjacent then
                    local index = adjacent:GetPlotIndex()
                    if not seen[index] then
                        seen[index] = true
                        queue[#queue + 1] = {plot = adjacent, distance = slot.distance + 1, index = index}
                    end
                end
            end
        end
        head = head + 1
    end
    table.sort(queue, function(a, b)
        if a.distance ~= b.distance then return a.distance < b.distance end
        return a.index < b.index
    end)
    return queue
end

local function Slot(unit)
    local domain = unit:GetDomainType()
    if domain == AIR then return 'air', (GameInfo.Units[unit:GetUnitType()].AirUnitCap or 1) end
    if domain == SEA then return 'sea', 1 end
    return unit:IsCombatUnit() and 'land' or 'civilian', 1
end

local function Occupancy(plot, owner)
    local used = {air = 0, sea = 0, land = 0, civilian = 0}
    local blocked = plot:IsFighting() or plot:IsGoody(-1) or plot:GetImprovementType() == camp
    for i = 0, plot:GetNumUnits() - 1 do
        local unit = plot:GetUnit(i)
        if unit and not unit:IsDead() and not unit:IsDelayedDeath() then
            if unit:GetOwner() ~= owner then blocked = true
            elseif not unit:IsCargo() and not unit:IsTrade() then
                local slot, cost = Slot(unit)
                used[slot] = used[slot] + cost
            end
        end
    end
    return used, blocked
end

local function GlobalAirSlots(player)
    local count = GameDefines.BASE_CITY_AIR_STACKING or 6
    for _, policy in ipairs(airPolicies) do
        if player:HasPolicy(policy.ID) and not player:IsPolicyBlocked(policy.ID) then
            count = count + policy.MaxAirUnitsChangeGlobal
        end
    end
    for city in player:Cities() do
        for _, building in ipairs(airBuildings) do
            count = count + city:GetNumBuilding(building.ID) * (building.AirModifierGlobal or 0)
        end
    end
    return count
end

local function CityAirSlots(city, count)
    for _, building in ipairs(airBuildings) do
        count = count + city:GetNumBuilding(building.ID) * (building.AirModifier or 0)
    end
    return count
end

local function Candidates(player, capital)
    local owner = player:GetID()
    local candidates = {land = {}, sea = {}, civilian = {}, air = {}, indexed = {}}
    local globalAirSlots = GlobalAirSlots(player)
    for _, entry in ipairs(M.Area(capital:Plot(), M.Config.radius)) do
        local plot = entry.plot
        if plot:GetOwner() == owner then
            local city = plot:GetPlotCity()
            if not city or city:GetOwner() == owner then
                entry.used, entry.blocked = Occupancy(plot, owner)
                entry.airSlots = city and CityAirSlots(city, globalAirSlots) or 0
                entry.port = city ~= nil
                candidates.indexed[entry.index] = entry
                if plot:IsWater() then
                    candidates.sea[#candidates.sea + 1] = entry
                else
                    candidates.land[#candidates.land + 1] = entry
                    candidates.civilian[#candidates.civilian + 1] = entry
                    if city then candidates.air[#candidates.air + 1] = entry end
                end
            end
        end
    end
    return candidates
end

local function Fits(unit, entry, slot, cost, origin, owner, revalidate)
    local plot = entry.plot
    local atHome = entry == origin
    local used, blocked = entry.used, entry.blocked
    if revalidate then
        if plot:GetOwner() ~= owner then return false end
        local city = plot:GetPlotCity()
        if (city and city:GetOwner() ~= owner) or (slot == 'air' and not city) then return false end
        if (slot == 'sea' and not atHome and not plot:IsWater())
            or ((slot == 'land' or slot == 'civilian') and plot:IsWater()) then return false end
        used, blocked = Occupancy(plot, owner)
    end
    if blocked then return false end
    local extra = atHome and 0 or cost
    if slot == 'air' then
        local load = revalidate and plot:CountNumAirUnits(-1) or used.air
        return load + extra <= entry.airSlots
    end
    -- One ordinary civilian slot is conservative for units with special
    -- stacking permissions. Some CP plots have a higher military limit.
    local limit = slot == 'civilian' and 1 or plot:GetUnitLimit()
    if used[slot] + extra > limit then return false end
    if not entry.port and not plot:IsWater() and slot == 'land'
        and used.land + used.sea + extra > limit then return false end
    if not unit:CanMoveThrough(plot) then return false end
    -- CP's Lua binding uses integer 1 for the destination flag. It tests both
    -- peaceful and attacking moves, so the separate occupant check is mandatory.
    return not revalidate or unit:CanMoveOrAttackInto(plot, 0, 1)
end

local function Find(unit, candidates, owner, revalidate)
    local origin = candidates.indexed[unit:GetPlot():GetPlotIndex()]
    local slot, cost = Slot(unit)
    for _, entry in ipairs(candidates[slot]) do
        if Fits(unit, entry, slot, cost, origin, owner, revalidate) then return entry, origin, slot, cost end
    end
    -- A ship already in a legal home port may dine there. New naval
    -- placements go to water, even when the Capital is coastal.
    if slot == 'sea' and origin and origin.port and Fits(unit, origin, slot, cost, origin, owner, revalidate) then
        return origin, origin, slot, cost
    end
end

function M.Plan(player, capital, units)
    local owner = player:GetID()
    local candidates, plan = Candidates(player, capital), {}
    for _, row in ipairs(units) do
        local unit = player:GetUnitByID(row.id)
        if M.Eligible(unit) and unit:GetOwner() == owner then
            local dest, origin, slot, cost = Find(unit, candidates, owner, false)
            if dest then
                plan[row.id] = dest
                if dest ~= origin then
                    dest.used[slot] = dest.used[slot] + cost
                    if origin then origin.used[slot] = origin.used[slot] - cost end
                end
            end
        end
    end
    return plan, candidates
end

function M.Recall(player, units, plan, candidates, duration, turn)
    local owner, count, waiting = player:GetID(), 0, {}
    local function RecallUnit(row, reserved)
        local unit = player:GetUnitByID(row.id)
        if not M.Eligible(unit) or unit:GetOwner() ~= owner then return false, 'unit unavailable' end
        local slot, cost = Slot(unit)
        local origin = candidates.indexed[unit:GetPlot():GetPlotIndex()]
        local dest = reserved
        if not dest or not Fits(unit, dest, slot, cost, origin, owner, true) then
            dest = Find(unit, candidates, owner, true)
        end
        if not dest then return false, 'no legal slot' end
        local born, experience = unit:GetGameTurnCreated(), unit:GetExperienceTimes100()
        if dest ~= origin then unit:SetXY(dest.plot:GetX(), dest.plot:GetY(), 0, 1, 0, 0) end
        -- Resolve again because native movement can fire other mods' callbacks.
        unit = player:GetUnitByID(row.id)
        if not unit or unit:GetOwner() ~= owner or unit:GetGameTurnCreated() ~= born
            or unit:IsDead() or unit:IsDelayedDeath() or unit:IsCargo()
            or not unit:At(dest.plot:GetX(), dest.plot:GetY())
            or (unit:GetDomainType() == LAND and unit:IsEmbarked()) then
            return false, 'native placement did not settle'
        end
        -- Native setXY can award fractional Scout XP for sight revealed by
        -- the relocation. Recall itself is not a scouting mission.
        if unit:GetExperienceTimes100() ~= experience then unit:SetExperienceTimes100(experience) end
        M.StartFeast(unit, duration, turn)
        unit:SetDamage(0)
        count = count + 1
        return true
    end
    for _, row in ipairs(units) do
        local ok, reason = RecallUnit(row, plan[row.id])
        if not ok then
            if reason == 'no legal slot' then waiting[#waiting + 1] = row
            else M.Debug(('player %d unit %d skipped: %s'):format(owner, row.id, reason)) end
        end
    end
    -- One bounded second pass uses vacancies created by lower-priority units
    -- later in the first pass. Units already feasting never enter this pass.
    for _, row in ipairs(waiting) do
        local ok, reason = RecallUnit(row)
        if not ok then M.Debug(('player %d unit %d skipped: %s'):format(owner, row.id, reason)) end
    end
    return count
end
