scoreboard players enable @a cos_menu
scoreboard players enable @a cos_title
scoreboard players enable @a cos_trail
execute as @a[scores={cos_menu=1..}] run function alekseyspack_cosmetics:menu
execute as @a[scores={cos_title=1..}] run function alekseyspack_cosmetics:title
execute as @a[scores={cos_trail=1..}] run function alekseyspack_cosmetics:trail
execute as @a[team=cos.exile,tag=!cos.own.title.exile] run team leave @s
execute as @a[team=cos.magister,tag=!cos.own.title.magister] run team leave @s
execute as @a[team=cos.aetherwright,tag=!cos.own.title.aetherwright] run team leave @s
execute as @a[team=cos.gilded,tag=!cos.own.title.gilded] run team leave @s
execute at @a[scores={cos_trail_on=1},tag=cos.own.trail.athanor_embers,gamemode=!spectator] run particle minecraft:small_flame ~ ~0.2 ~ 0.25 0.1 0.25 0.01 1
execute at @a[scores={cos_trail_on=2},tag=cos.own.trail.violet_arcana,gamemode=!spectator] run particle minecraft:witch ~ ~0.2 ~ 0.25 0.1 0.25 0.01 1
execute at @a[scores={cos_trail_on=3},tag=cos.own.trail.transmutation,gamemode=!spectator] run particle minecraft:electric_spark ~ ~0.2 ~ 0.25 0.1 0.25 0.01 1
execute at @a[scores={cos_trail_on=4},tag=cos.own.trail.void_motes,gamemode=!spectator] run particle minecraft:reverse_portal ~ ~0.2 ~ 0.25 0.1 0.25 0.01 1
execute at @a[scores={cos_trail_on=5},tag=cos.own.trail.triumvirate,gamemode=!spectator] run particle minecraft:dust{color:[0.62,0.3,0.9],scale:1.0} ~ ~0.2 ~ 0.25 0.1 0.25 0.01 1
