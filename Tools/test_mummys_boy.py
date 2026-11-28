"""Exercise the real recall, feast and AI Lua with a deterministic Civ V API mock."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '.modbuddy/test-deps311'))
from lupa.lua51 import LuaRuntime


MOCK = r'''
turn, speed, activeID = 100, 3, 0
save, Players, Teams, alerts = {}, {}, {}, {}
GameInfoTypes = {CIVILIZATION_TRENT_MUMMYS_BOY = 7, BUILDING_TRENT_MUMMYS_BOY_DINING_TABLE = 19,
    PROMOTION_TRENT_MUMMYS_BOY_FINE_FEAST = 20, PROMOTION_TRENT_MUMMYS_BOY_FINE_FEAST_SHORT = 21,
    IMPROVEMENT_BARBARIAN_CAMP = 8}
GameDefines = {BASE_CITY_AIR_STACKING = 2, MAX_PLAYERS = 64}
DomainTypes = {DOMAIN_LAND = 1, DOMAIN_SEA = 2, DOMAIN_AIR = 3}
MissionTypes = {MISSION_SKIP = 0}
CommandTypes = {COMMAND_CANCEL_ALL = 1, COMMAND_CANCEL = 2, COMMAND_STOP_AUTOMATION = 3}
NotificationTypes = {NOTIFICATION_GENERIC = 1}
GameInfo = {Units = {[1] = {AirUnitCap = 1}}, GameSpeeds = {
    [0] = {Type='GAMESPEED_QUICK'}, {Type='GAMESPEED_STANDARD'}, {Type='GAMESPEED_EPIC'},
    {Type='GAMESPEED_MARATHON'}, {Type='GAMESPEED_CUSTOM', TrainPercent=225}}}
local function Rows(items)
    return function()
        local i=0
        return function() i=i+1; return items[i] end
    end
end
GameInfo.Buildings = Rows({{ID=5,AirModifier=2},{ID=6,AirModifierGlobal=1}})
GameInfo.Policies = Rows({{ID=9,MaxAirUnitsChangeGlobal=1}})
Game = {GetGameTurn=function()return turn end, GetGameSpeedType=function()return speed end,
        GetActivePlayer=function()return activeID end}
Locale = {ConvertTextKey=function(key)return key end}
Modding = {OpenSaveData=function()
    return {GetValue=function(k)return save[k] end, SetValue=function(k,v)save[k]=v end}
end}
local function EventGroup()
    return setmetatable({}, {__index=function(group, key)
        local handlers = {}
        local event = setmetatable({Add=function(f)handlers[#handlers+1]=f end}, {__call=function(_, ...)
            for _, f in ipairs(handlers) do if f(...)==false then return false end end
            return true
        end})
        group[key]=event
        return event
    end})
end
function ResetEvents() GameEvents, LuaEvents, Events = EventGroup(), EventGroup(), EventGroup() end
ResetEvents()
local MapPlots, serial = {}, 0
local neighbours = {{1,0},{1,-1},{0,-1},{-1,0},{-1,1},{0,1}}
local function key(x,y)return x..':'..y end
Map = {}
function Map.PlotDirection(x,y,d)
    return MapPlots[key(x+neighbours[d+1][1],y+neighbours[d+1][2])]
end
function Map.PlotDistance(a,b,c,d)return math.max(math.abs(a-c),math.abs(b-d),math.abs(a+b-c-d)) end
function Plot(x,y,owner,water)
    local p = {x=x,y=y,owner=owner,water=water,units={},limit=1,index=serial}
    serial=serial+1; MapPlots[key(x,y)]=p
    function p:GetX()return self.x end
    function p:GetY()return self.y end
    function p:GetOwner()return self.owner end
    function p:IsWater()return self.water end
    function p:GetPlotIndex()return self.index end
    function p:GetPlotCity()return self.city end
    function p:GetNumUnits()return #self.units end
    function p:GetUnit(i)return self.units[i+1] end
    function p:GetUnitLimit()return self.limit end
    function p:GetImprovementType()return self.improvement or -1 end
    function p:IsFighting()return self.fighting or false end
    function p:IsGoody()return self.goody or false end
    function p:IsVisible()return true end
    function p:CountNumAirUnits()
        local count=0
        for _, u in ipairs(self.units)do if u.domain==3 and not u.cargo and not u.dead then count=count+1 end end
        return count
    end
    return p
end
function City(p, id, tableCount)
    local c = {p=p,id=id,owner=p.owner,buildings={[19]=tableCount},damage=0}
    p.city=c
    local owner=Players[p.owner]
    owner.cities[#owner.cities+1]=c
    function c:Plot()return self.p end
    function c:GetID()return self.id end
    function c:GetName()return 'Capital '..self.id end
    function c:GetOwner()return self.owner end
    function c:GetTeam()return self.owner end
    function c:GetNumBuilding(id)return self.buildings[id] or 0 end
    function c:GetDamage()return self.damage end
    function c:GetMaxHitPoints()return 200 end
    return c
end
function Player(id,civ,human)
    local p={id=id,civ=civ,human=human,units={},order={},cities={},isActive=true}
    Players[id]=p
    Teams[id]={IsAtWar=function(_, other)return other~=id and p.war or false end,
        GetAtWarCount=function()return p.war and 1 or 0 end}
    function p:GetID()return self.id end
    function p:GetTeam()return self.id end
    function p:IsAlive()return true end
    function p:IsTurnActive()return self.isActive end
    function p:IsHuman()return self.human end
    function p:GetCivilizationType()return self.civ end
    function p:GetCapitalCity()return self.capital end
    function p:GetUnitByID(id)return self.units[id] end
    function p:Units()
        local i=0
        return function()
            repeat i=i+1 until not self.order[i] or self.units[self.order[i]]
            return self.units[self.order[i]]
        end
    end
    function p:Cities()return Rows(self.cities)() end
    function p:HasPolicy()return self.policy or false end
    function p:IsPolicyBlocked()return self.blockedPolicy or false end
    function p:GetPlotDanger()return self.capDanger or 0 end
    function p:AddNotification(_, _, title)alerts[#alerts+1]=title end
    return p
end
function Unit(player,id,p,domain,military,hp)
    local u={owner=player.id,id=id,p=p,domain=domain,military=military,hp=hp,born=turn,
        moves=120,queue=2,auto=true,promos={},xp=47,script='arbitrary script data',name='Veteran'}
    player.units[id]=u
    player.order[#player.order+1]=id
    p.units[#p.units+1]=u
    function u:GetOwner()return self.owner end
    function u:GetTeam()return self.owner end
    function u:GetID()return self.id end
    function u:GetUnitType()return 1 end
    function u:GetDomainType()return self.domain end
    function u:GetPlot()return self.p end
    function u:GetX()return self.p.x end
    function u:GetY()return self.p.y end
    function u:IsAt(x,y)return self.p.x==x and self.p.y==y end
    u.At=u.IsAt
    function u:IsDead()return self.dead or false end
    function u:IsDelayedDeath()return self.dying or false end
    function u:IsBusy()return self.busy or false end
    function u:IsImmobile()return self.domain==3 end
    function u:IsTrade()return self.trade or false end
    function u:IsCargo()return self.cargo or false end
    function u:HasCargo()return self.transport or false end
    function u:IsCombatUnit()return self.military end
    function u:IsCanDefend()return self.military and self.domain~=3 end
    function u:IsRanged()return self.ranged or false end
    function u:IsCanAttackWithMove()return self.military and not self.ranged end
    function u:IsFound()return self.settler or false end
    function u:IsBarbarian()return self.owner==63 end
    function u:IsInvisible()return false end
    function u:IsEmbarked()return self.embarked or false end
    function u:IsAutomated()return self.auto end
    function u:SetMoves(n)self.moves=n end
    function u:SetDamage(n)self.hp=100-n end
    function u:GetDamage()return 100-self.hp end
    function u:GetMaxHitPoints()return 100 end
    function u:GetLevel()return self.level or 1 end
    function u:GetExperienceTimes100()return self.xp end
    function u:SetExperienceTimes100(n)self.xp=n end
    function u:GetDanger()return self.danger or 0 end
    function u:GetGameTurnCreated()return self.born end
    function u:DoCommand(command)
        if not GameEvents.CanDoCommand(self.owner,self.id,command) then return end
        if command==1 then self.queue=0 elseif command==3 then self.auto=false end
    end
    function u:SetHasPromotion(id,on)self.promos[id]=on and (self.promos[id] or turn) or nil end
    function u:IsHasPromotion(id)return self.promos[id]~=nil end
    function u:GetTurnPromotionGained(id)return self.promos[id] or 0 end
    function u:CanMoveThrough(dest)
        return not dest.impassable and (self.domain==1 and not dest.water
            or self.domain==2 and (dest.water or dest.city~=nil))
            and GameEvents.CanMoveInto(self.owner,self.id,dest.x,dest.y,false,false)
    end
    function u:CanMoveOrAttackInto(dest,_,flags)
        assert(flags==1)
        return self:CanMoveThrough(dest) and (not dest.tooDeep or self.deep)
    end
    function u:SetXY(x,y,group,update,show,visible)
        assert(group==0 and update==1 and show==0 and visible==0)
        if self.failMove then return end
        for i, old in ipairs(self.p.units) do if old==self then table.remove(self.p.units,i) break end end
        self.p=assert(MapPlots[key(x,y)]); self.p.units[#self.p.units+1]=self
        self.xp=self.xp+10
        if self.domain==1 and not self.p.water then self.embarked=false end
        GameEvents.UnitSetXY(self.owner,self.id,x,y)
    end
    return u
end
function Ready(id)
    local result={}; LuaEvents.TrentMummysBoyQuery(id,result); return result
end
function Call(id)
    local info,result=Ready(id),{}
    LuaEvents.TrentMummysBoyRequest(id,info.capital,info.duration,result); return result.success
end
function Tick(id,n)
    turn=n
    for u in Players[id]:Units() do u.moves=120 end
    GameEvents.PlayerDoTurn(id)
end
function Home(tableCount,isHuman)
    local p=Player(0,7,isHuman~=false)
    local capital=Plot(0,0,0)
    local ring=Plot(1,0,0)
    local remote=Plot(40,0,0)
    p.capital=City(capital,1,tableCount or 0)
    return p,capital,ring,remote
end
'''


CASES = {
    'in-place recall, sorting, home defense, queued missions and independent status': '''
        p,cap,ring,far=Home()
        a=Unit(p,7,far,1,true,20); b=Unit(p,2,ring,1,true,100); w=Unit(p,3,far,1,false,67)
        q=Player(1,8,true); x=Unit(q,2,far,1,true,10)
        assert(Ready(0).ready and not Ready(1).visible and Call(0))
        assert(b.p==cap and a.p==ring and w.p==cap and x.hp==10)
        assert(a==p.units[7] and a.xp==47 and a.name=='Veteran' and a.script=='arbitrary script data')
        assert(a.hp==100 and b.hp==100 and w.hp==100 and a.queue==0 and not a.auto)
        assert(Ready(0).remaining==20 and Call(0)==nil and #alerts==1)
        for mission=1,80 do assert(not GameEvents.CanStartMission(0,3,mission)) end
        assert(GameEvents.CanStartMission(0,3,0) and GameEvents.CanStartMission(1,2,1))
        assert(not GameEvents.CanDoCommand(0,7,75) and not GameEvents.PlayerCanGiftUnit(0,1,7))
        assert(not GameEvents.CanHaveAnyUpgrade(0,7) and not GameEvents.PlayerCanDisbandUnit(0,7))
        assert(not GameEvents.UnitCanPillage(0,7) and GameEvents.CanMoveInto(0,7,1,0))
        assert(not GameEvents.CanMoveInto(0,7,0,0))
        Tick(0,101); assert(a.moves==0 and not GameEvents.CanStartMission(0,7,10))
        Tick(0,102); assert(a.moves==120 and GameEvents.CanStartMission(0,7,10) and not a:IsHasPromotion(20))
        assert(#alerts==2 and Ready(0).remaining==18)
    ''',
    'reload, 1-turn feast, capital change, city sale and two Household players': '''
        p,cap,ring,far=Home(1)
        a=Unit(p,1,far,1,true,1)
        other=Player(1,7,true); c=Plot(10,10,1); other.capital=City(c,2,0)
        b=Unit(other,1,c,1,true,30)
        assert(Call(0) and a:IsHasPromotion(21))
        p.capital.buildings[19]=0
        activeID=1; assert(Call(1) and b:IsHasPromotion(20))
        activeID=0; p.capital=City(ring,3,30)
        Reload(); Events.LoadScreenClose()
        assert(Ready(0).remaining==20 and a:IsHasPromotion(21) and a.moves==0)
        Tick(0,101); Tick(1,101)
        assert(a.moves==120 and b.moves==0 and not a:IsHasPromotion(21))
        Tick(1,102); assert(b.moves==120 and not b:IsHasPromotion(20))
        Tick(0,120); assert(Call(0) and a.p==ring and a:IsHasPromotion(21))
    ''',
    'no capital, no space, engine failure, neutral blockers and no cooldown': '''
        p=Player(0,7,true); far=Plot(40,0,0); a=Unit(p,1,far,1,true,27)
        assert(Ready(0).reason=='NO_CAPITAL' and not Call(0))
        cap=Plot(0,0,0); p.capital=City(cap,1)
        other=Player(1,8,false); blocker=Unit(other,1,cap,1,false,5)
        assert(Call(0)==false and a.p==far and a.hp==27 and Ready(0).remaining==0)
        blocker.dead=true; a.failMove=true
        assert(Call(0)==false and a.p==far and a.hp==27 and Ready(0).remaining==0)
        a.failMove=false; assert(Call(0) and a.hp==100 and not blocker:IsHasPromotion(20))
    ''',
    'air capacity, alternate city, sea terrain, cargo exclusion and disembarkation': '''
        p,cap,ring,far=Home(); alt=City(ring,2,5)
        blockedWater=Plot(0,1,0,true); blockedWater.tooDeep=true
        water=Plot(-1,1,0,true)
        remoteWater=Plot(30,0,0,true)
        a=Unit(p,1,remoteWater,1,true,20); a.embarked=true
        ship=Unit(p,2,remoteWater,2,true,10)
        carrier=Unit(p,3,remoteWater,2,true,40); carrier.transport=true
        cargo=Unit(p,4,remoteWater,3,true,32); cargo.cargo=true
        for id=5,10 do Unit(p,id,far,3,true,10) end
        trade=Unit(p,11,far,1,false,3); trade.trade=true
        assert(Call(0) and not a.embarked and a.p==cap and ship.p==water)
        assert(cap:CountNumAirUnits()==2 and ring:CountNumAirUnits()==2)
        assert(p.units[9].p==far and p.units[9].hp==10 and p.units[10].hp==10)
        assert(carrier.p==remoteWater and carrier.hp==40 and cargo.hp==32 and trade.hp==3)
    ''',
    'city and empire air capacity upgrades and inland no-water skip': '''
        p,cap,ring,far=Home()
        p.capital.buildings[5]=1; p.capital.buildings[6]=1; p.policy=true
        for id=1,7 do Unit(p,id,far,3,true,10) end
        navy=Unit(p,8,far,2,true,4)
        assert(Call(0) and cap:CountNumAirUnits()==6 and p.units[7].hp==10 and navy.hp==4)
    ''',
    'construction during confirmation, no duration reduction from other cities': '''
        p,cap,ring,far=Home(0); City(ring,2,100); a=Unit(p,1,far,1,true,90)
        assert(Ready(0).duration==2)
        result={}; p.capital.buildings[19]=20; LuaEvents.TrentMummysBoyRequest(0,1,2,result)
        assert(result.confirmAgain and a.hp==90 and Ready(0).duration==1)
        assert(Call(0)); Tick(0,101); assert(a.moves==120)
    ''',
    'death, recycled identity and native conversion follow the original deadline': '''
        p,cap,ring,far=Home()
        a=Unit(p,1,far,1,true,60); b=Unit(p,2,far,1,false,50)
        assert(Call(0)); Tick(0,101)
        GameEvents.UnitPrekill(0,1); a.dead=true; p.units[1]=nil
        new=Unit(p,1,far,1,true,20)
        assert(GameEvents.CanStartMission(0,1,10) and new.moves==120)
        q=Player(1,8,false); copied=Unit(q,99,ring,1,false,100)
        GameEvents.UnitConverted(0,1,2,99); GameEvents.UnitPrekill(0,2)
        assert(not GameEvents.CanStartMission(1,99,10) and copied.moves==0)
        Reload(); Events.LoadScreenClose(); Tick(1,102)
        assert(GameEvents.CanStartMission(1,99,10) and not copied:IsHasPromotion(20))
    ''',
    'all speeds and custom TrainPercent': '''
        p=Home()
        for i,expected in ipairs({5,7,10,20,16})do speed=i-1; assert(Ready(0).cooldown==expected) end
    ''',
    'AI passes on healthy armies and recalls endangered veterans at war': '''
        p,cap,ring,far=Home(0,false); p.war=true
        for i=1,4 do Unit(p,i,far,1,i<3,90) end
        Tick(0,100); assert(not save.TRENT_MUMMYS_BOY_0_NEXT_DINNER)
        for i=1,4 do p.units[i].military=true; p.units[i].hp=i<=2 and 30 or 90; p.units[i].danger=30 end
        p.units[1].level=4
        Tick(0,101)
        assert(p.units[1].p==cap and p.units[2].p==ring and p.units[3].p==far)
        assert(save.TRENT_MUMMYS_BOY_0_NEXT_DINNER==121)
    ''',
    'AI defends with space, avoids a doomed city and avoids abandoning a winning siege': '''
        p,cap,ring,far=Home(0,false); p.war=true
        q=Player(1,8,false); a=Unit(p,1,far,1,true,100); b=Unit(p,2,far,1,true,100)
        Unit(q,1,Plot(0,1,1),1,true,100); Unit(q,2,Plot(-1,1,1),1,true,100)
        p.capDanger=30; p.capital.damage=180
        Tick(0,100); assert(a.p==far and b.p==far)
        p.capital.damage=30
        Tick(0,101); assert(a.p==cap and b.p==ring)
        siege=City(Plot(41,0,1),3,0); siege.damage=175
        p.capDanger=0; p.capital.damage=0
        for i=3,6 do x=Unit(p,i,far,1,true,i<=4 and 30 or 100); x.danger=30 end
        Tick(0,121); assert(save.TRENT_MUMMYS_BOY_0_NEXT_DINNER==121)
    ''',
    'bounded 230-unit placement and 34 major players with isolated turn callbacks': '''
        p,cap,ring,far=Home()
        for q=-10,10 do for r=-10,10 do
            if Map.PlotDistance(0,0,q,r)<=10 and not ((q==0 or q==1) and r==0) then Plot(q,r,0) end
        end end
        p.capital:Plot().owner=0
        for i=1,230 do Unit(p,i,far,1,true,45) end
        for i=1,33 do Player(i,8,false) end
        for i=1,33 do Tick(i,100) end
        assert(Call(0))
        local count=0
        for i=1,230 do
            local u=p.units[i]
            if u.p~=far then count=count+1; assert(u.p:GetNumUnits()==1 and u.hp==100) end
        end
        assert(count==230 and #alerts==1)
    ''',
}


def run():
    for title, body in CASES.items():
        lua = LuaRuntime()
        lua.execute(MOCK)
        sources = {path.name: path.read_text(encoding='utf-8-sig')
                   for path in (ROOT / 'Lua').glob('TrentMummysBoy_*.lua')}
        lua.globals().include = lambda name: lua.execute(sources[name])
        lua.execute("""function Reload()
            TrentMummysBoy=nil; ResetEvents(); include('TrentMummysBoy_Gameplay.lua')
        end
        Reload()""")
        try:
            lua.execute(body)
        except Exception as error:
            raise AssertionError(title) from error
        print(f'PASS: {title}')


if __name__ == '__main__':
    run()
