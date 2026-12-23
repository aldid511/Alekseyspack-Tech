tellraw @s {"text":"Your cosmetics (click to wear)","color":"light_purple"}
execute if entity @s[tag=cos.own.title.exile] run tellraw @s [{"text":"  [Exile]","color":"light_purple","clickEvent":{"action":"run_command","value":"/trigger cos_title set 1"}}]
execute if entity @s[tag=cos.own.title.magister] run tellraw @s [{"text":"  [Magister]","color":"dark_purple","clickEvent":{"action":"run_command","value":"/trigger cos_title set 2"}}]
execute if entity @s[tag=cos.own.title.aetherwright] run tellraw @s [{"text":"  [Aetherwright]","color":"aqua","clickEvent":{"action":"run_command","value":"/trigger cos_title set 3"}}]
execute if entity @s[tag=cos.own.title.gilded] run tellraw @s [{"text":"  [Gilded]","color":"gold","clickEvent":{"action":"run_command","value":"/trigger cos_title set 4"}}]
execute if entity @s[tag=cos.own.trail.athanor_embers] run tellraw @s [{"text":"  [Athanor Embers]","color":"light_purple","clickEvent":{"action":"run_command","value":"/trigger cos_trail set 1"}}]
execute if entity @s[tag=cos.own.trail.violet_arcana] run tellraw @s [{"text":"  [Violet Arcana]","color":"light_purple","clickEvent":{"action":"run_command","value":"/trigger cos_trail set 2"}}]
execute if entity @s[tag=cos.own.trail.transmutation] run tellraw @s [{"text":"  [Transmutation Sparks]","color":"light_purple","clickEvent":{"action":"run_command","value":"/trigger cos_trail set 3"}}]
execute if entity @s[tag=cos.own.trail.void_motes] run tellraw @s [{"text":"  [Void Motes]","color":"light_purple","clickEvent":{"action":"run_command","value":"/trigger cos_trail set 4"}}]
execute if entity @s[tag=cos.own.trail.triumvirate] run tellraw @s [{"text":"  [Triumvirate Dust]","color":"light_purple","clickEvent":{"action":"run_command","value":"/trigger cos_trail set 5"}}]
tellraw @s [{"text":"  [No title]","color":"gray","clickEvent":{"action":"run_command","value":"/trigger cos_title set 100"}}]
tellraw @s [{"text":"  [No trail]","color":"gray","clickEvent":{"action":"run_command","value":"/trigger cos_trail set 100"}}]
scoreboard players reset @s cos_menu
