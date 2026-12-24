-- SPDX-License-Identifier: MIT
-- Watches a few numbers of the loaded world and celebrates when one passes the next goal.

local POPUP_SECONDS = 7
local BURST_FRAMES, BURST_FPS = 12, 20
local BAR_STEPS = 10

mt2.config.define("popup", {type="boolean", default=true, label="Open the window for a new milestone"})
mt2.config.define("effects", {type="boolean", default=true, label="Animations"})

-- 10, 25, 50, 100, 250, 500, ... without an upper end.
local function goal(index, base)
    local step = {1, 2.5, 5}
    return math.floor(base * step[(index - 1) % 3 + 1] * 10 ^ ((index - 1) // 3))
end

local function short(value)
    local sign = value < 0 and "-" or ""
    local text = tostring(math.floor(math.abs(value)))
    local grouped = text:reverse():gsub("(%d%d%d)", "%1,"):reverse():gsub("^,", "")
    return sign .. grouped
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

-- `best` keeps the highest value seen in this world, so a dip never repeats a celebration.
local tracks = {
    {id="players", name="Players online", base=10, headline="%s players online at once!",
        read=function(simulation) return simulation.logged_in_subscribers end},
    {id="cash", name="Cash", base=10000, headline="%s cash in the bank!",
        read=function(simulation) return simulation.cash end},
    {id="income", name="Best income in one day", base=1000, headline="%s earned in a single day!", read=best_day},
}

local loaded, open, popup_until = false, false, nil
local now, elapsed, burst_at = 0, 0, nil
local queue, headline = {}, "Your next milestone is waiting."

local function save(track)
    mt2.storage.set("track." .. track.id, {best=track.best, reached=track.reached, first_day=track.first_day}, "world")
end

local function measure()
    local simulation = mt2.world.simulation()
    for _, track in ipairs(tracks) do
        local value, first_visit = track.read(simulation, track), not track.best
        track.value = value
        if first_visit or value > track.best then
            local before = track.reached or 0
            track.best, track.reached = value, before
            while value >= goal(track.reached + 1, track.base) do track.reached = track.reached + 1 end
            -- On the first visit the goals this world already passed count without a celebration.
            if track.reached > before and not first_visit then
                queue[#queue + 1] = track.headline:format(short(goal(track.reached, track.base)))
            end
            save(track)
        end
    end
end

local function forget()
    loaded, queue, burst_at, popup_until = false, {}, nil, nil
    headline = "Your next milestone is waiting."
    for _, track in ipairs(tracks) do
        track.value, track.best, track.reached, track.first_day, track.day, track.income = nil, nil, nil, nil, nil, nil
    end
end

mt2.events.on("world_ready", function()
    forget()
    for _, track in ipairs(tracks) do
        local stored = mt2.storage.get("track." .. track.id, nil, "world")
        if type(stored) == "table" then track.best, track.reached, track.first_day = stored.best, stored.reached, stored.first_day end
    end
    loaded, elapsed = true, 0
end)
mt2.events.on("world_leave", forget)

mt2.events.on("update", function(event)
    now = now + event.dt
    if not loaded then return end
    elapsed = elapsed + event.dt
    if elapsed >= 1 then elapsed = 0; measure() end
    if #queue > 0 and (not burst_at or now - burst_at > 2) then
        headline = table.remove(queue, 1)
        burst_at = now
        mt2.log.info("Milestone: " .. headline)
        if mt2.config.get("popup") and (not open or popup_until) then open, popup_until = true, now + POPUP_SECONDS end
    end
    if popup_until and now >= popup_until then open, popup_until = false, nil end
end)

local function bar(track)
    if not track.value then return 0 end
    local from = track.reached > 0 and goal(track.reached, track.base) or 0
    local part = (track.value - from) / (goal(track.reached + 1, track.base) - from)
    return math.floor(math.max(0, math.min(1, part)) * BAR_STEPS)
end

mt2.events.on("render", function()
    local app = mt2.ui.app({id="main", title="Milestones"})
    if app.open_requested then open, popup_until = true, nil end
    local widgets = {
        {id="banner", type="panel", x=16, y=16, width=568, height=84, tone="preview"},
        {id="headline", type="text", x=32, y=40, width=536, height=44, size=24, text=headline},
    }
    for index, track in ipairs(tracks) do
        local y = 116 + (index - 1) * 82
        local known = track.value ~= nil
        widgets[#widgets + 1] = {id=track.id .. "_box", type="panel", x=16, y=y, width=568, height=74, tone="subtle"}
        widgets[#widgets + 1] = {id=track.id .. "_name", type="text", x=32, y=y + 10, width=250, height=24, size=16, text=track.name}
        widgets[#widgets + 1] = {id=track.id .. "_value", type="text", x=290, y=y + 10, width=278, height=24, size=16,
            text=known and (short(track.value) .. " of " .. short(goal(track.reached + 1, track.base))) or "Load a world", tone="muted"}
        widgets[#widgets + 1] = {id=track.id .. "_bar", type="image", x=32, y=y + 42, width=536, height=18,
            path=("assets/bar%02d.png"):format(bar(track))}
    end
    local frame = burst_at and math.floor((now - burst_at) * BURST_FPS) or BURST_FRAMES
    local bursting = frame < BURST_FRAMES and mt2.config.get("effects")
    widgets[#widgets + 1] = {id="burst", type="image", x=100, y=0, width=400, height=338, visible=bursting,
        path=bursting and ("assets/burst%02d.png"):format(frame) or ""}
    local result = mt2.ui.native({id="main", open=open, width=600, height=376, widgets=widgets})
    if result.ready and open and not result.open then open, popup_until = false, nil end
end)
