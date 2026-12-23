package dev.aleksey.prestige;

import dev.aleksey.prestige.data.TeamPrestige;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.network.chat.Component;
import net.minecraft.util.RandomSource;

/**
 * What the Triumvirate says about a run. Each of the three voices has VARIANTS lines per grade in en_us.json
 * (judge.alekseysprestige.voice1.grade0.0 and so on). They are never kind, only less cruel.
 */
public final class Judgement {
    /** Points a run needs for grade 1, 2 and 3. Below the first it is grade 0. First guess; tune with quest rewards. */
    private static final int[] GRADES = {3, 8, 15};
    private static final int VARIANTS = 2;

    private Judgement() {}

    /** Call before the run is reset. */
    public static List<Component> of(TeamPrestige team, RandomSource random) {
        int grade = 0;
        while (grade < GRADES.length && team.runPoints >= GRADES[grade]) grade++;

        List<Component> lines = new ArrayList<>();
        lines.add(line(team.runs == 0 ? "intro_first" : "intro", team.runs + 1));
        lines.add(line("tally", team.runQuests.size(), team.runPoints));
        for (int voice = 1; voice <= 3; voice++) {
            lines.add(line("voice" + voice + ".grade" + grade + "." + random.nextInt(VARIANTS)));
        }
        lines.add(line("outro"));
        return lines;
    }

    private static Component line(String key, Object... args) {
        return Component.translatable("judge.alekseysprestige." + key, args);
    }
}
