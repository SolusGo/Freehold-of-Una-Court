include('IconSupport')

local atlas = 'TRENT_MUMMYS_BOY_ABILITY_ATLAS'
local snapshot, confirmedID, confirmedCapital, confirmedDuration
local function Text(key, ...) return Locale.ConvertTextKey('TXT_KEY_TRENT_MUMMYS_BOY_' .. key, ...) end

local function Close()
    confirmedID, confirmedCapital, confirmedDuration = nil, nil, nil
    Controls.DinnerModal:SetHide(true)
end

local function Refresh()
    snapshot = {}
    LuaEvents.TrentMummysBoyQuery(Game.GetActivePlayer(), snapshot)
    local visible = snapshot.visible and not UI.IsCityScreenUp()
    Controls.Dinnertime:SetHide(not visible)
    if not visible then Close() return end
    if confirmedID and (not snapshot.ready or Game.GetActivePlayer() ~= confirmedID) then Close() end
    Controls.Dinnertime:SetDisabled(not snapshot.ready)
    local tooltip = Text('TOOLTIP', snapshot.duration, snapshot.cooldown)
    if snapshot.reason then tooltip = Text(snapshot.reason) .. '[NEWLINE][NEWLINE]' .. tooltip end
    Controls.Dinnertime:SetToolTipString(tooltip)
    local label = snapshot.remaining > 0 and Text('COOLDOWN', snapshot.remaining) or Text('ABILITY_BUTTON')
    Controls.DinnerLabel:SetText(label)
end

local function Open()
    Refresh()
    if not snapshot.ready or Controls.Dinnertime:IsHidden() then return end
    confirmedID, confirmedCapital, confirmedDuration = Game.GetActivePlayer(), snapshot.capital, snapshot.duration
    Controls.DinnerMessage:SetText(Text('CONFIRM', confirmedDuration))
    Controls.DinnerModal:SetHide(false)
end

Controls.Dinnertime:RegisterCallback(Mouse.eLClick, Open)
Controls.DinnerCancel:RegisterCallback(Mouse.eLClick, Close)
Controls.DinnerConfirm:RegisterCallback(Mouse.eLClick, function()
    local id, capital, duration = confirmedID, confirmedCapital, confirmedDuration
    if id == nil then return end
    Close()
    local result = {}
    LuaEvents.TrentMummysBoyRequest(id, capital, duration, result)
    Refresh()
    if result.confirmAgain then Open()
    elseif result.success == false then Events.GameplayAlertMessage(Text('NO_RECALL')) end
end)

ContextPtr:SetInputHandler(function(message, key)
    if confirmedID == nil then return false end
    if message == KeyEvents.KeyDown and key == Keys.VK_ESCAPE then Close() end
    return true
end)

IconHookup(0, 32, atlas, Controls.DinnerIcon)
IconHookup(0, 45, atlas, Controls.ConfirmIcon)
Controls.DinnerTitle:SetText(Text('ABILITY_BUTTON'))
Controls.DinnerConfirm:SetText(Text('ABILITY_BUTTON'))
Controls.DinnerCancel:SetText(Text('CANCEL'))
LuaEvents.TrentMummysBoyChanged.Add(Refresh)
Events.ActivePlayerTurnStart.Add(Refresh)
Events.ActivePlayerTurnEnd.Add(function() Close() Refresh() end)
Events.SerialEventEnterCityScreen.Add(function() Close() Controls.Dinnertime:SetHide(true) end)
Events.SerialEventExitCityScreen.Add(Refresh)
Events.SerialEventCityInfoDirty.Add(Refresh)
Events.GameplaySetActivePlayer.Add(function() Close() Refresh() end)
Events.LoadScreenClose.Add(Refresh)
Refresh()
