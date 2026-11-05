-- nodaysidle Compound: loaded last so it wins over looknfeel.lua.

local TYRES = { "rgb(ff3333)", "rgb(ffd12e)", "rgb(f0f0f0)", "rgb(43b02a)", "rgb(3d9be0)" }
local AMBER = "rgb(ffb000)"

hl.config({
  general = {
    border_size = 2,
    gaps_in = 4,
    gaps_out = { top = 2, right = 10, bottom = 10, left = 10 },
  },
  decoration = {
    rounding = 0,
    blur = { enabled = false },
    shadow = { enabled = false },
  },
})

o.window({ tag = "transparent-window" }, { opacity = "1 1" })
o.window({ tag = "default-opacity" }, { opacity = "1.0 1.0" })
o.window({ tag = "chromium-based-browser" }, { opacity = "1.0 1.0" })
o.window({ tag = "firefox-based-browser" }, { opacity = "1.0 1.0" })

local function tyre_border(workspace)
  local color = workspace and TYRES[workspace.id] or AMBER
  hl.config({ general = { col = { active_border = color } } })
end

hl.on("workspace.active", tyre_border)
hl.on("config.reloaded", function()
  local monitor = hl.get_active_monitor()
  tyre_border(monitor and monitor.active_workspace)
end)
