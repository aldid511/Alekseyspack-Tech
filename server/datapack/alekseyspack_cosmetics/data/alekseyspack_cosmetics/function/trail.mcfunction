execute if entity @s[scores={cos_trail=1},tag=cos.own.trail.athanor_embers] run scoreboard players set @s cos_trail_on 1
execute if entity @s[scores={cos_trail=2},tag=cos.own.trail.violet_arcana] run scoreboard players set @s cos_trail_on 2
execute if entity @s[scores={cos_trail=3},tag=cos.own.trail.transmutation] run scoreboard players set @s cos_trail_on 3
execute if entity @s[scores={cos_trail=4},tag=cos.own.trail.void_motes] run scoreboard players set @s cos_trail_on 4
execute if entity @s[scores={cos_trail=5},tag=cos.own.trail.triumvirate] run scoreboard players set @s cos_trail_on 5
execute if score @s cos_trail matches 100 run scoreboard players reset @s cos_trail_on
scoreboard players reset @s cos_trail
