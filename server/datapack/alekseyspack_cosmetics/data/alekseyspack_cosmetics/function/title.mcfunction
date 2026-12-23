execute if entity @s[scores={cos_title=1},tag=cos.own.title.exile] run team join cos.exile @s
execute if entity @s[scores={cos_title=2},tag=cos.own.title.magister] run team join cos.magister @s
execute if entity @s[scores={cos_title=3},tag=cos.own.title.aetherwright] run team join cos.aetherwright @s
execute if entity @s[scores={cos_title=4},tag=cos.own.title.gilded] run team join cos.gilded @s
execute if score @s cos_title matches 100 run function alekseyspack_cosmetics:title_off
scoreboard players reset @s cos_title
