-- SPDX-License-Identifier: MIT
-- A shelf of trophies for the loaded world. A new trophy shows a message and is celebrated when the player opens the shelf.

local NOTICE_SECONDS, NEWS_SECONDS = 6, 3
local BURST_FRAMES, BURST_FPS = 8, 14
local RING_STEPS = 10
local SHELF_X, SHELF_STEP, TROPHY = 208, 69, 60

mt2.config.define("notice", {type="boolean", default=true, label="Message for a new trophy", description="Appears at the top of the screen while you play."})
mt2.config.define("effects", {type="boolean", default=true, label="Animations", description="Moving rings and sparks on the trophy shelf."})

local function full(value)
    local sign = value < 0 and "-" or ""
    local text = tostring(math.floor(math.abs(value)))
    return sign .. text:reverse():gsub("(%d%d%d)", "%1,"):reverse():gsub("^,", "")
end

local function short(value)
    for _, unit in ipairs({{1e6, "M"}, {1e3, "K"}}) do
        if value >= unit[1] then return (("%.1f"):format(value / unit[1]):gsub("%.0$", "")) .. unit[2] end
    end
    return tostring(value)
end

-- Returns the best finished day. The day of the first visit is left out, because a new world books its
-- starting money as income on that day.
local function best_day(simulation, track)
    local ledger, best = simulation.ledger, track.best or 0
    if not ledger then return best end
    track.first_day = track.first_day or ledger.day
    if track.day and track.day ~= ledger.day and track.day ~= track.first_day then best = math.max(best, track.income) end
    track.day, track.income = ledger.day, ledger.income
    return best
end

-- `best` keeps the highest value seen in this world, so a dip never takes a trophy away.
-- `shown` counts the trophies already on the shelf; earned ones above it wait there for their celebration.
local tracks = {
    {id="players", name="Players online", detail="%s right now", goal="%s players online",
        goals={10, 50, 100, 250, 500, 1000}, read=function(simulation) return simulation.logged_in_subscribers end},
    {id="cash", name="Cash", detail="%s in the bank", goal="%s cash in the bank",
        goals={250000, 500000, 1000000, 2500000, 5000000, 10000000}, read=function(simulation) return simulation.cash end},
    {id="income", name="Best day", detail="%s earned", goal="%s earned in one day",
        goals={1000, 5000, 10000, 25000, 50000, 100000}, read=best_day},
}
local total = 0
for _, track in ipairs(tracks) do total = total + #track.goals end

local loaded, open = false, false
local now, elapsed = 0, 0
local news = nil

local function earned(track)
    local count = 0
    for _, goal in ipairs(track.goals) do if (track.best or 0) >= goal then count = count + 1 end end
    return count
end

local function goal_text(track, index) return track.goal:format(full(track.goals[index])) end

local function save(track)
    mt2.storage.set("track." .. track.id, {best=track.best, first_day=track.first_day, shown=track.shown}, "world")
end

local function measure()
    local simulation = mt2.world.simulation()
    for _, track in ipairs(tracks) do
        local value, first_visit, before = track.read(simulation, track), not track.best, earned(track)
        track.value = value
        if first_visit or value > track.best then
            track.best = value
            -- On the first visit the trophies this world already deserves are on the shelf without a celebration.
            if first_visit then track.shown, before = earned(track), earned(track) end
            for index = before + 1, earned(track) do
                local text = goal_text(track, index)
                mt2.log.info("Trophy earned: " .. text)
                if not open and mt2.config.get("notice") then
                    mt2.ui.notify("New trophy: " .. text .. "! See it under Mods... > MT2 Milestones.", NOTICE_SECONDS)
                end
            end
            save(track)
        end
    end
end

local function forget()
    loaded, news = false, nil
    for _, track in ipairs(tracks) do
        track.value, track.best, track.shown, track.first_day, track.day, track.income = nil, nil, nil, nil, nil, nil
    end
end

mt2.events.on("world_ready", function()
    forget()
    for _, track in ipairs(tracks) do
        local stored = mt2.storage.get("track." .. track.id, nil, "world")
        if type(stored) == "table" then
            track.best, track.first_day = stored.best, stored.first_day
            track.shown = stored.shown or earned(track)
        end
    end
    loaded, elapsed = true, 0
end)
mt2.events.on("world_leave", forget)

-- Puts the next waiting trophy on the shelf.
local function celebrate()
    for _, track in ipairs(tracks) do
        if track.shown and track.shown < earned(track) then
            track.shown = track.shown + 1
            news = {track=track, index=track.shown, at=now}
            save(track)
            return
        end
    end
    news = nil
end

mt2.events.on("update", function(event)
    now = now + event.dt
    if not loaded then return end
    elapsed = elapsed + event.dt
    if elapsed >= 1 then elapsed = 0; measure() end
    if not open then news = nil
    elseif not news or now - news.at > NEWS_SECONDS then celebrate() end
end)

-- The next goal is the one with the most progress.
local function next_goal()
    local best, part
    for _, track in ipairs(tracks) do
        local goal = track.goals[(track.shown or 0) + 1]
        local progress = goal and math.max(0, track.value or 0) / goal
        if goal and (not part or progress > part) then best, part = track, progress end
    end
    return best
end

local function lines()
    if not loaded then return "Trophies for your MMO", "Load a world to see its trophies." end
    local count = 0
    for _, track in ipairs(tracks) do count = count + (track.shown or 0) end
    local shelf = ("%d of %d trophies earned."):format(count, total)
    if news then return "New trophy: " .. goal_text(news.track, news.index) .. "!", shelf end
    local track = next_goal()
    if not track then return "Every trophy is yours!", shelf end
    return "Next: " .. goal_text(track, (track.shown or 0) + 1), shelf .. " Grow your MMO to earn the next one."
end

mt2.events.on("render", function()
    local app = mt2.ui.app({id="main", title="Milestones"})
    if app.open_requested then open = true end
    -- A closed window needs no widgets. Building them on every frame costs more than the rest of the mod.
    if not open then return end
    local effects = mt2.config.get("effects")
    local headline, subline = lines()
    local widgets = {
        {id="header", type="image", x=16, y=16, width=608, height=104, path="assets/header.png"},
        {id="headline", type="text", x=132, y=36, width=484, height=32, size=24, text=headline},
        {id="subline", type="text", x=132, y=74, width=484, height=24, size=16, text=subline, tone="muted"},
    }
    local function add(widget) widgets[#widgets + 1] = widget end
    for row, track in ipairs(tracks) do
        local y, count = 130 + (row - 1) * 102, track.shown or 0
        add({id=track.id .. "_box", type="panel", x=16, y=y, width=608, height=94, tone="subtle"})
        add({id=track.id .. "_name", type="text", x=32, y=y + 22, width=172, height=24, size=18, text=track.name})
        add({id=track.id .. "_value", type="text", x=32, y=y + 48, width=172, height=24, size=14, tone="muted",
            text=track.value and track.detail:format(full(track.value)) or ""})
        for index, goal in ipairs(track.goals) do
            local x, id = SHELF_X + (index - 1) * SHELF_STEP, track.id .. index
            local state = index <= count and tostring(index) or index == count + 1 and loaded and "next" or "later"
            local overlay
            if news and news.track == track and news.index == index then
                local flash = math.floor((now - news.at) * 5)
                if effects and flash < 8 and flash % 2 == 0 then overlay = "shine" end
            elseif state == "next" then
                local step = math.floor(math.max(0, math.min(1, (track.value or 0) / goal)) * RING_STEPS)
                if step > 0 then overlay = ("ring%02d"):format(step) end
            end
            add({id=id, type="image", x=x, y=y + 5, width=TROPHY, height=TROPHY, path=("assets/%s_%s.png"):format(track.id, state)})
            add({id=id .. "_over", type="image", x=x, y=y + 5, width=TROPHY, height=TROPHY, visible=overlay ~= nil,
                path=overlay and "assets/" .. overlay .. ".png" or ""})
            local label = short(goal)
            add({id=id .. "_goal", type="text", x=math.floor(x + TROPHY / 2 - #label * 4), y=y + 68, width=60, height=20, size=14,
                text=label})
        end
    end
    local frame = news and math.floor((now - news.at) * BURST_FPS) or BURST_FRAMES
    local bursting = frame < BURST_FRAMES and effects
    add({id="burst", type="image", x=16, y=16, width=608, height=300, visible=bursting,
        path=bursting and ("assets/burst%02d.png"):format(frame) or ""})
    local result = mt2.ui.native({id="main", open=true, width=640, height=444, widgets=widgets})
    if result.ready and not result.open then open = false end
end)
