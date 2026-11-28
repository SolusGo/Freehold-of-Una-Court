local M = TrentMummysBoy
M.Config = {
    debug = false,
    radius = 10,
    cooldown = {GAMESPEED_QUICK = 5, GAMESPEED_STANDARD = 7, GAMESPEED_EPIC = 10, GAMESPEED_MARATHON = 20},
    feast = 2,
    tableFeast = 1,
    ai = {
        defenceRadius = 3,
        minReinforcements = 2,
        minMilitary = 4,
        criticalHealth = 0.35,
        criticalFraction = 0.40,
        minimumSaveFraction = 0.50,
        minimumPressureDamage = 20,
        veteranLevel = 4,
        siegeHealth = 0.50,
    },
}

local ids = GameInfoTypes
M.civilization = ids.CIVILIZATION_TRENT_MUMMYS_BOY
M.diningTable = ids.BUILDING_TRENT_MUMMYS_BOY_DINING_TABLE
M.feastPromotion = ids.PROMOTION_TRENT_MUMMYS_BOY_FINE_FEAST
M.shortPromotion = ids.PROMOTION_TRENT_MUMMYS_BOY_FINE_FEAST_SHORT
M.text = 'TXT_KEY_TRENT_MUMMYS_BOY_'

function M.Debug(message)
    if M.Config.debug then print('Trent Dinnertime: ' .. message) end
end

function M.Player(id)
    local player = Players[id]
    if player and player:IsAlive() and player:GetCivilizationType() == M.civilization then return player end
end

function M.Duration(capital)
    return capital:GetNumBuilding(M.diningTable) > 0 and M.Config.tableFeast or M.Config.feast
end

function M.Cooldown()
    local speed = GameInfo.GameSpeeds[Game.GetGameSpeedType()]
    local base = M.Config.cooldown.GAMESPEED_STANDARD
    return speed and (M.Config.cooldown[speed.Type] or math.max(1, math.floor(base * (speed.TrainPercent or 100) / 100 + 0.5))) or base
end

function M.Notify(player, title, body, plot, ...)
    if not player:IsHuman() then return end
    player:AddNotification(NotificationTypes.NOTIFICATION_GENERIC,
        Locale.ConvertTextKey(M.text .. body, ...), Locale.ConvertTextKey(M.text .. title),
        plot and plot:GetX() or -1, plot and plot:GetY() or -1)
end
