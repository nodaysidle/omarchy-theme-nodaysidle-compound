-- nodaysidle Compound: colors. Layout overrides live in hyprland-final.lua,
-- which loads after ~/.config/hypr/looknfeel.lua.

local amber = "rgb(ffb000)"
local carbon = "rgb(1c1f27)"

hl.config({
  general = {
    col = {
      active_border = amber,
      inactive_border = carbon,
    },
  },

  group = {
    col = {
      border_active = amber,
      border_inactive = carbon,
      border_locked_active = amber,
      border_locked_inactive = carbon,
    },
    groupbar = {
      col = {
        active = "rgb(ffb000)",
        inactive = "rgb(14161c)",
      },
      text_color = "rgb(0d0e12)",
      text_color_inactive = "rgb(9a9eab)",
      blur = false,
    },
  },
})
