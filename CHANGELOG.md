# Changelog

What changed in the [Football League Simulator](https://football-league-simulator.streamlit.app/) and when, newest first. Only changes you'd notice as a visitor, or that change how the predictions are made — not every commit.

**New** = new feature · **Improved** = better at something it already did · **Model** = how the probabilities are calculated · **Fixed** = bug fix

---

## 21 December 2026

- **New:** A light/dark switch (🌙/☀️) next to the language buttons. The site is light unless you pick dark, instead of following the device setting, so nobody gets dark mode by accident. ?theme=dark opens it in dark.
- **Model:** The betting odds are fetched on every run, not only when a league table has changed, so the chances keep moving during breaks (an injury during an international break, say).
- **Improved:** The trend chart joins each update to the next, through breaks too, instead of holding the line flat until the next game. For a finished league it ends on the day the league ended, instead of carrying on at 100% and 0%.
- **Improved:** Once a title or relegation is settled, its card says so, like the race cards already did: "Decided: the champions" with just the champion, and "Decided: relegated" with just the relegated teams. Cards whose longer list has no one new no longer show "Show more".

## 16 December 2026

- **Improved:** Once a league has finished, "Biggest changes" and the ▲▼ changes show the season's final week, instead of disappearing a week after the last game.
- **Improved:** Section titles in normal sentence case without the small capitals label above them, "How this simulation works" as one row of steps that open their details on hover (or tap), with the text brought up to date, a calmer header without the glow or the pulsing dot, a new "About me", and slightly bigger text in the cards and small print (nothing under 12px), with long club names wrapping instead of being cut off.
- **Improved:** Club names without the prefixes and suffixes nobody uses ("Bournemouth", "Union Berlin", "Hoffenheim", "Inter", "Ajax").
- **New:** Italian, the fifth language, with its own dates ("16 dicembre 2026"), table headers (SQUADRA, G, DR, PT) and form letters (V, N, P). The site opens in Italian for browsers set to it, or with ?lang=it.
- **Model:** Betting-market ratings carry over the summer break, so the first weeks of a new season start from last season's prices instead of falling back on the goals model. Ratings during the season are unchanged.
- **Model:** The starting baselines for newly promoted and relegated teams now come from three seasons pooled (2023/24 to 2025/26) instead of one: 41 promoted teams across the big five leagues and 9 teams relegated from the Premier League, instead of 14 and 3.

## 3 December 2026

- **Fixed:** The Brasileirão page crashed once the season finished, because the final table was read with one column too many.
- **Fixed:** For a finished league, "Biggest changes", the ▲▼ changes and the trend chart now end at the final outcome (100% or 0%), instead of at the last run before the final round.
- **Improved:** Once a league has finished, "How the chances have moved" starts with the teams that made it (the champion, the top places or the relegated teams) plus the two that missed out with the highest chance at some point in the season.
- **Improved:** In the Championship, the trend chart's and Biggest changes' "Promotion" is now "Automatic promotion", like the card, as the play-offs promote a team too.

## 30 November 2026

- **Improved:** The Brasileirão table shows both wins and goal difference (it showed wins in place of goal difference), the first two tiebreaks there.
- **Fixed:** A team with one game left showed "Next 1 games" in its hover; it now says "Next game".

## 27 November 2026

- **Fixed:** The headline cards only list teams with some chance in that race. The expanded relegation card always showed eight teams, so when only seven could still go down (Brazil, 27 Nov), the eighth was a 0% team picked at random from the ties, such as 2nd-placed Palmeiras.
- **Improved:** Once a race for the top places is decided (no team outside the cut-off can still get in), its card shows the teams that made it, from the top, instead of the teams either side of the cut-off.
- **Improved:** The headline cards show four teams before "Show more" instead of three (the race cards two either side of the cut-off), and the title card keeps four rows even when fewer teams can still win it, filling them in league-table order. Shorter card subtitles, so they fit on one line.
- **Improved:** "Biggest changes" shows the week's largest moves even when the team is also on another card (it used to leave those out, so in the Premier League only two were left), and lists four before "Show more", like the cards beside it.

## 24 November 2026

- **Improved:** Hovering a team name shows its next three games instead of two, soonest first.
- **Improved:** In the Brasileirão, the table shows each team's wins where the other leagues show goal difference, since wins are the first tiebreak there.
- **Fixed:** A game that had kicked off but wasn't in the results yet dropped out of a team's hover, from both its next games and its last results. It now stays under the next games until its result is in.
- **Improved:** The twice-daily updates are rescheduled so the morning one comes after Brazil's late games. GitHub usually starts them hours late, and the update times now allow for that.

## 23 November 2026

- **Model:** In the Brasileirão, teams level on points are now ranked by number of wins first, then goal difference, then goals scored, as the league's rules say (it was goal difference first). Wins are counted in every simulated season, so a team that ends level on points but with more wins finishes above. The other eight leagues still rank teams level on points by goal difference.

## 3 November 2026

- **Model:** Team strengths now come from what the last six weeks of betting odds imply (was a quarter odds, three quarters goals). Tested on four seasons of pre-match odds from football-data.co.uk: chosen on 2023/24 and 2024/25, where using the odds fully was best at every stage of the season in all nine leagues, then confirmed, unchanged, on 2025/26 and 2026/27. Goals still set the strength of a team the market has barely priced, and stand in when there are no odds. Forecasts also became slightly less confident, which matches how often favourites actually win. The season's earlier daily runs were re-run with the new model and the cleaned odds, so the trend chart and the ▲▼ changes compare like with like.
- **Fixed:** Betting odds taken while a match was being played are no longer used. The odds feed kept listing games after kick-off, and those in-play prices follow the score, not the teams (one had Tottenham at 94% to beat Everton). They were 168 of the 18,248 prices saved since March, but each match's latest price feeds the market-based team ratings, so they pulled some ratings off. They're removed from the saved history, and only matches that haven't kicked off are kept from now on.

## 2 November 2026

- **New:** "How the chances have moved": each team's chance of the title, the top places or relegation after every update this season, as a chart in the clubs' own colours. It starts with the teams most in the race, and any team can be added. Point at a line to pick out that team; the line stays flat while no games are played (Brazil's World Cup break, for example).
- **New:** Every percentage on the headline cards shows how much it moved in the last 7 days (▲▼).
- **New:** A "Biggest changes" card in every league: this week's other big moves (3 points or more, in races still open) that the cards alongside don't already show.
- **New:** The season chart marks every matchday, labels every fifth, and shades the stretches with no league games, named by their reason (international break, World Cup 2026, Taça de Portugal). Catch-up games played during a break (Brazil, 2 and 3 Oct) don't split it.
- **New:** Hover a team name for its next two games as well as its last five results, latest date first.
- **Model:** The season's earlier daily runs were re-run with the current model, using only what was known on each day, so the trend chart and the ▲▼ changes compare like with like (the model changed several times this season). Brazil also gets the weeks after the World Cup break when games were played but the simulator wasn't running yet (17 July to 9 August). The original runs are kept as they were published.
- **Improved:** A cleaner page: lighter top section with the byline linking to LinkedIn instead of a floating contact box, slimmer league buttons, one consistent type scale and more even spacing between sections.
- **Improved:** On phones, the table now shows the points and the title chance next to each team without scrolling sideways, and the ninth league button spans the row instead of sitting alone.
- **Removed:** The "Download table as CSV" button.
- **Fixed:** Every game now counts exactly once: either in the table's points or in the simulated games still to play. When the league table is slower than the results (on 1 Nov the evening update missed Union Berlin vs. Köln, Telstar vs. Utrecht and Excelsior vs. Twente), the missing results are added to the table from their scores. A game already played can no longer be simulated again. Each update checks that every team's played and remaining games add up to a full season, and a league that doesn't add up keeps its last predictions until the next update.

## 26 October 2026

- **Fixed:** Recent results no longer go missing when the results feed is slow. A game counts as played once it has kicked off and has a final score, even before the feed marks it finished (on 26 Oct the morning update missed every Sunday game, Barcelona vs. Real Madrid included). Results already saved are never dropped, and each update checks the results against the league table, so any games the feed is still missing are picked up by the next update.
- **Fixed:** The last-five-results hover shows new results as soon as the data updates, instead of up to an hour later.
- **Improved:** The data now updates twice a day (03:30 and 13:00 UTC), so late results show up the same day.

## 23 October 2026 — Headline cards, table zones and a big usability pass

- **New:** Headline cards above the table: *Title race*, *Champions League race* (the teams either side of the top-4 cut-off — the real battle, not the obvious top teams) and *Relegation battle*. The Championship gets *Automatic promotion* and *Play-off race* cards, Brazil a *Libertadores race*. Click any card to expand it into a longer ranking, with the cut-off line marked.
- **New:** League-table zones: a coloured stripe on the position column for Champions League, possible 5th Champions League place (Premier League, La Liga, Serie A, Bundesliga), promotion, play-offs and relegation, with a legend.
- **New:** Hover a team name to see its last 5 results (date, W/D/L, score, opponent, home/away).
- **New:** Hover any percentage for a plain-English explanation, e.g. *"Chelsea: 21.37% chance of finishing 4th"*.
- **New:** "Matchday 9 of 38 · 29 to play" under each league name, so it's clear how settled the predictions are.
- **New:** Shareable links — the league and language live in the URL (`?league=laliga_spain&lang=es`), and the browser tab names the league.
- **New:** The site opens in the visitor's own language (Spanish, French or Portuguese) when their browser is set to one.
- **Improved:** Redesigned "last updated" badge: *"Updated 5 hours ago"* with the exact time in the visitor's own time zone, and a status dot that turns amber if the daily update is late.
- **Improved:** "How This Simulation Works" uses the full page width in an even 4 + 4 grid; phone layout polished.
- **Improved:** Layout checked from phones to wide screens: league buttons never split words on laptops and tablets (two rows of 5 + 4 below 1280px), headline cards never leave one card alone on a row, the language buttons scroll away with the banner instead of floating over the page, and the update badge stacks neatly on phones.
- **Fixed:** Stray grey lines that stayed on screen while scrolling (a focus frame added in Streamlit 1.66), and a slight sideways scroll on the whole page.
- **Fixed:** League buttons broken by a Streamlit update (labels squashed to "Premier League ..."); Streamlit is now pinned so updates can't silently break the layout again.

## 20 October 2026

- **Model:** Team strengths now include what the betting market thinks. The model works backwards from the last six weeks of odds (recent prices count more) to estimate each team's attack and defence, and blends it in at 25% market / 75% goals. News the market picks up — transfers, new managers, injuries — now affects every remaining fixture, not just the next round. In a backtest this made forecasts slightly but measurably more accurate.
- **Improved:** Rewrote the "How This Simulation Works" steps in all four languages to match how the model now works.

## 19 October 2026

- **New:** Goal difference (GD) column in the table, in the standard order: position, team, played, goal difference, points.

## 12–14 October 2026

- **Model:** Newly promoted and relegated teams start from updated baselines, measured from how such teams actually did last season.
- **Fixed:** A league no longer disappears from the app when its standings fail to download (the Premier League vanished on 14 Oct); the app keeps the last good data instead.
- **Fixed:** On days the standings changed, some remaining matches were treated as already played, producing false 100% predictions.

## 9–10 September 2026 — Four languages

- **New:** Language switcher: English, Spanish, French and Brazilian Portuguese, including dates and table headers.
- **Improved:** New full-width green hero banner ("9 Leagues · Updated Daily"), a step-card "How This Simulation Works" section with a new *Home Advantage* step, and a reworked mobile layout.

## 2 September 2026

- **Improved:** Simulation engine rewritten to run all 10,000 seasons at once — about 90× faster, same results.
- **Model:** Tuned how quickly the model trusts this season's results, with promoted and relegated teams leaning more on their starting baseline than established teams; by the halfway point every team is judged on this season alone.
- **Fixed:** When the fixtures feed came back incomplete for a team, its remaining fixtures are now restored from the previous day (this had caused false 100% positions for four Premier League teams on 30–31 Aug).

## 19–21 August 2026

- **New:** Portugal's Primeira Liga — nine leagues in total.
- **Model:** Newly promoted teams start below average and teams relegated into the Championship above average, based on how past promoted/relegated teams actually performed; the effect fades as the season goes on.
- **Improved:** On desktop, position, team, games and points stay frozen while you scroll sideways through the percentages.

## 9–11 August 2026 — New season and a redesign

- **New:** Switched to the 2026/27 season, with promoted and relegated clubs in every league (Brazil stays on its calendar-year season).
- **Improved:** Visual redesign: green colour scheme, the Inter font, restyled cards and buttons, and dark mode that follows the device setting.
- **New:** League buttons replace the dropdown menu.
- **Model:** Team strength now uses the current and previous season, so one or two early results no longer swing a team's chances (PSV had shown near-zero title odds after a single draw). Early-season caution is set per team, and home advantage and average goals weight recent matches more.
- **Fixed:** The daily update works again after ESPN started blocking automated requests from cloud servers.
- **Fixed:** Matches missing from the fixtures feed are added back, so every team plays its full schedule in the simulation.

## 2 May 2026

- **New:** Leagues whose season has finished show the final table instead of simulating it.

## 17–22 April 2026

- **New:** The Dutch Eredivisie.
- **New:** "What-if" scenario analysis, first used to simulate the Premier League title race under different Manchester City vs Arsenal results.
- **Improved:** The daily update re-runs whenever any team has played, not only when league positions change.
- **Fixed:** Standings downloads are more robust against being blocked.

## 1–4 April 2026

- **Model:** Early in a season, team ratings are pulled towards the league average so a few results don't make predictions overconfident; the effect fades to nothing by the halfway point.
- **Fixed:** Each league uses its own season start date, so Brazil's calendar-year season counts only this season's matches.
- **Improved:** The daily update is more reliable: it retries failed data sources, can't overlap with itself, and never publishes results built from incomplete data.

## 28–31 March 2026 — Beyond the top five

- **New:** Brazil's Série A — the first league outside Europe.
- **New:** The EFL Championship (England's second tier).
- **New:** README and MIT open-source licence.

## 7–10 March 2026 — Launch

- **New:** First version: the Premier League, Serie A, La Liga, Bundesliga and Ligue 1, showing each team's chance of finishing in every position.
- **Model:** Each remaining match uses bookmakers' odds (margin removed) where available, otherwise a goals model from each team's attack and defence with home advantage; the rest of the season is simulated 10,000 times.
- **Data:** Standings from ESPN, fixtures and results from Football-Data.org, odds from The Odds API.
- **New:** Simulations re-run automatically every day.
- **New:** "How This Simulation Works" section, CSV download, About Me section, and a mobile-friendly table.
