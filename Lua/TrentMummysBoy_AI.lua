local M = TrentMummysBoy
local A = M.Config.ai
local LAND = DomainTypes.DOMAIN_LAND

local function Distance(a, b) return Map.PlotDistance(a:GetX(), a:GetY(), b:GetX(), b:GetY()) end
local function Critical(unit) return unit:GetDamage() >= (1 - A.criticalHealth) * unit:GetMaxHitPoints() end

local function EnemySiege(unit, team)
    for dir = 0, 5 do
        local plot = Map.PlotDirection(unit:GetX(), unit:GetY(), dir)
        local city = plot and plot:GetPlotCity()
        if city and team:IsAtWar(city:GetTeam()) and city:GetDamage() >= A.siegeHealth * city:GetMaxHitPoints() then
            return true
        end
    end
    return false
end

function M.Consider(player, capital, turn)
    local team = Teams[player:GetTeam()]
    local centre, units = capital:Plot(), M.Snapshot(player)
    local military, critical, distant, home, endangered, veterans, siege, settlers = 0, 0, 0, 0, 0, 0, 0, 0
    local atWar = team:GetAtWarCount(false) > 0
    local short = M.Duration(capital) == M.Config.tableFeast
    for _, row in ipairs(units) do
        local unit = player:GetUnitByID(row.id)
        if unit:IsCombatUnit() then
            military = military + 1
            local away = Distance(unit, centre) > A.defenceRadius
            if unit:GetDomainType() == LAND then
                if away then distant = distant + 1 else home = home + 1 end
            end
            if Critical(unit) then
                critical = critical + 1
                if atWar and unit:GetDanger() > 0 then endangered = endangered + 1 end
                if unit:GetLevel() >= A.veteranLevel then veterans = veterans + 1 end
            elseif atWar and away and EnemySiege(unit, team) then
                siege = siege + 1
            end
        elseif unit:IsFound() and Distance(unit, centre) > A.defenceRadius and unit:GetDanger() == 0 then
            settlers = settlers + 1
        end
    end
    local preserve = atWar and military >= A.minMilitary and critical >= military * A.criticalFraction
        and endangered >= 1 and critical + veterans + endangered >= siege * 2 + settlers + (short and 2 or 3)
    local defend = false
    if distant >= A.minReinforcements then
        local pressure, adjacent = 0, 0
        for _, entry in ipairs(M.Area(centre, A.defenceRadius)) do
            local plot = entry.plot
            if plot:IsVisible(player:GetTeam()) then
                for index = 0, plot:GetNumUnits() - 1 do
                    local enemy = plot:GetUnit(index)
                    if enemy and enemy:IsCombatUnit() and not enemy:IsDelayedDeath() and not enemy:IsCargo()
                        and (team:IsAtWar(enemy:GetTeam()) or enemy:IsBarbarian())
                        and not enemy:IsInvisible(player:GetTeam(), false) then
                        pressure = pressure + 1
                        if entry.distance == 1 and enemy:IsCanAttackWithMove() then adjacent = adjacent + 1 end
                    end
                end
            end
        end
        local danger = player:GetPlotDanger(centre)
        local cityHP = capital:GetMaxHitPoints() - capital:GetDamage()
        -- A city already facing lethal immediate damage needs an army that
        -- can act now. Recalled units can defend but cannot launch a sortie.
        defend = pressure >= 2 and (pressure >= home or danger >= A.minimumPressureDamage)
            and (adjacent == 0 or danger < cityHP)
            and (pressure > siege or danger >= A.minimumPressureDamage)
        if adjacent > 0 and danger >= cityHP then return end
    end
    if not defend and not preserve then return end

    local plan, candidates = M.Plan(player, capital, units)
    local reinforcement, savable = 0, 0
    for _, row in ipairs(units) do
        local dest = plan[row.id]
        if dest then
            local unit = player:GetUnitByID(row.id)
            if unit:IsCombatUnit() and Critical(unit) then savable = savable + 1 end
            if row.rank <= 2 and Distance(unit, centre) > A.defenceRadius and dest.distance <= A.defenceRadius then
                reinforcement = reinforcement + 1
            end
        end
    end
    local reason
    if defend and reinforcement >= A.minReinforcements then reason = 'capital defence'
    elseif preserve and savable >= math.max(2, critical * A.minimumSaveFraction) then reason = 'military preservation' end
    if reason then
        M.Debug(('AI player %d turn %d: %s, reinforcements=%d, critical recall=%d/%d, siege=%d')
            :format(player:GetID(), turn, reason, reinforcement, savable, critical, siege))
        M.Activate(player:GetID(), units, plan, candidates)
    end
end
