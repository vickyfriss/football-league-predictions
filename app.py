# -------------------------------
# 1️⃣ IMPORTS
import streamlit as st
import pickle
import pandas as pd
import numpy as np
import os
import time
import html
import altair as alt
import streamlit.components.v1 as st_components
import re
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
from matplotlib import pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

# -------------------------------
# 2️⃣ STREAMLIT APP CONFIG
st.set_page_config(page_title="Football League Simulator", layout="wide", page_icon="⚽")

# -------------------------------
# 2️⃣.5 INTERNATIONALISATION (English / Spanish / French / Italian / Brazilian Portuguese)
# League names (Premier League, La Liga, Bundesliga, etc.) and country codes are
# never translated -- they're proper nouns used the same way across languages
# in football media everywhere. Only page chrome (labels, headings, captions) is.

MONTH_NAMES = {
    "en": ["January", "February", "March", "April", "May", "June", "July",
           "August", "September", "October", "November", "December"],
    "es": ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio",
           "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"],
    "pt-BR": ["Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho", "Julho",
              "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"],
    "fr": ["Janvier", "Février", "Mars", "Avril", "Mai", "Juin", "Juillet",
           "Août", "Septembre", "Octobre", "Novembre", "Décembre"],
    "it": ["Gennaio", "Febbraio", "Marzo", "Aprile", "Maggio", "Giugno", "Luglio",
           "Agosto", "Settembre", "Ottobre", "Novembre", "Dicembre"],
}

# Short month names for the team-form dates ("17 Oct") -- written out rather
# than cut from MONTH_NAMES, since French juin/juillet would both become "jui"
SHORT_MONTHS = {
    "en": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
    "es": ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"],
    "pt-BR": ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"],
    "fr": ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."],
    "it": ["gen", "feb", "mar", "apr", "mag", "giu", "lug", "ago", "set", "ott", "nov", "dic"],
}

COLUMN_LABELS = {
    "en": {"POS": "POS", "TEAM": "TEAM", "GP": "GP", "PTS": "PTS", "GD": "GD"},
    "es": {"POS": "POS", "TEAM": "EQUIPO", "GP": "PJ", "GD": "DG", "PTS": "PTS"},
    "pt-BR": {"POS": "POS", "TEAM": "TIME", "GP": "J", "GD": "SG", "PTS": "PTS"},
    "fr": {"POS": "POS", "TEAM": "ÉQUIPE", "GP": "MJ", "GD": "DB", "PTS": "PTS"},
    "it": {"POS": "POS", "TEAM": "SQUADRA", "GP": "G", "GD": "DR", "PTS": "PT"},
}

# Club names without the prefixes and suffixes nobody uses day to day
# ("AFC", "1. FC", "TSG", "07"), so the proper name reads cleanly. Display
# only: the data, colours and lookups all keep the full names.
SHORT_NAMES = {
    "AFC Bournemouth": "Bournemouth",
    "1. FC Union Berlin": "Union Berlin", "TSG Hoffenheim": "Hoffenheim",
    "SC Paderborn 07": "Paderborn",
    "Internazionale": "Inter", "Ajax Amsterdam": "Ajax",
    "Feyenoord Rotterdam": "Feyenoord",
}


def short_name(team):
    return SHORT_NAMES.get(team, team)
# Brazil's table shows wins where the other leagues show goal difference
WINS_LABEL = {"en": "W", "es": "PG", "pt-BR": "V", "fr": "G", "it": "V"}

TRANSLATIONS = {
    "en": {
        "hero_title": "Football League Simulator",
        "hero_byline": "by Victoria Friss de Kereki",
        "hero_lead": "Every remaining fixture, played 10,000 times.",
        "hero_description": "Each team’s chance of finishing in every position, from the title to relegation, built from results and betting odds.",
        "loading_spinner": "Loading simulation data...",
        "data_not_ready": "⚠️ Simulation data not ready yet. Please reload later.",
        "last_run": "Simulations last run on: {date} UTC",
        "ago_now": "just now",
        "ago_minutes": "{n} min ago",
        "ago_hour": "1 hour ago",
        "ago_hours": "{n} hours ago",
        "ago_day": "1 day ago",
        "ago_days": "{n} days ago",
        "updated_ago": "Updated {ago}",
        "season_progress": "Matchday {md} of {total} · {left} to play",
        "results_header": "{league} Simulation Results",
        "table_caption": "Chance of each finishing position, from 10,000 simulated seasons",
        "cell_tooltip": "{team}: {pct} chance of finishing {pos}",
        "last_games": "Last {n} games",
        "next_games": "Next {n} games",
        "next_game": "Next game",
        "form_W": "W",
        "form_D": "D",
        "form_L": "L",
        "form_home": "H",
        "form_away": "A",
        "card_title_title": "Title race",
        "card_title_sub": "Chance of winning the league",
        "card_title_sub_settled": "Decided: the champions",
        "card_race_title_ucl": "Champions League race",
        "card_race_title_promotion": "Automatic promotion race",
        "card_race_title_libertadores": "Libertadores race",
        "card_playoff_title": "Play-off race",
        "card_race_sub": "Top-{n} chance, around the cut-off",
        "card_race_sub_settled": "Decided: these are the top {n}",
        "card_rel_title": "Relegation battle",
        "card_rel_sub": "Chance of relegation ({first}–{last})",
        "card_rel_sub_playoff": "Chance of direct relegation ({first}–{last})",
        "card_rel_sub_settled": "Decided: relegated",
        "card_rel_sub_settled_playoff": "Decided: directly relegated",
        "card_movers_title": "Biggest changes",
        "card_movers_sub": "This week’s biggest moves",
        "card_movers_sub_final": "The final week’s biggest moves",
        "zone_ucl": "Champions League",
        "zone_top_maybe": "Possible 5th Champions League place",
        "zone_promotion": "Promotion",
        "zone_libertadores": "Libertadores",
        "zone_top_playoff": "Promotion play-offs",
        "zone_rel_playoff": "Relegation play-off",
        "zone_relegation": "Relegation",
        "zones_note": "Zones based on current position",
        "card_show_more": "Show more",
        "card_show_less": "Show less",
        "card_cutoff": "Top-{n} cut-off",
        "m_title": "Title",
        "m_top_ucl": "Top {n}",
        "m_top_promotion": "Automatic promotion",
        "m_top_libertadores": "Libertadores",
        "m_playoff": "Top {n}",
        "m_relegation": "Relegation",
        "delta_note": "▲▼ change in the last 7 days (since {date})",
        "delta_note_final": "▲▼ change in the season’s final week (since {date})",
        "delta_tip": "Change since {date}",
        "trend_title": "How the chances have moved",
        "trend_sub": "Each team’s chance after every update this season",
        "trend_teams": "Teams",
        "md_short": "MD",
        "no_games": "No games",
        "break_international": "International break",
        "break_world_cup": "World Cup 2026",
        "trend_empty": "Not enough updates yet this season to show a trend.",
        "trend_date": "Date",
        "trend_team": "Team",
        "methodology_title": "How this simulation works",
        "methodology_intro": (
            "This simulation combines <b>historical results</b> and <b>betting odds</b> to estimate match outcome probabilities.  "
            "It then runs <b>10,000 Monte Carlo simulations</b> for all remaining fixtures to calculate how likely each team is to finish in each league position."
        ),
        "step1_title": "Standings:",
        "step1_desc": "the current table, from <a href=\"https://www.espn.com/soccer/standings/_/league/ENG.1/season/2026\" target=\"_blank\">ESPN</a>",
        "step2_title": "Fixtures:",
        "step2_desc": "past results and the games left, from the <a href=\"https://www.football-data.org/\" target=\"_blank\">Football-Data.org API</a>",
        "step3_title": "Betting odds:",
        "step3_desc": "bookmakers’ prices from <a href=\"https://the-odds-api.com/\" target=\"_blank\">The Odds API</a>, with their margin removed",
        "step4_title": "Team strengths:",
        "step4_desc": "each team’s attack and defence, from the last six weeks of odds. Teams with few prices lean on goals, and last season’s prices carry over between seasons.",
        "step_home_title": "Home advantage:",
        "step_home_desc": "each league’s own home-versus-away scoring gap",
        "step5_title": "Match probabilities:",
        "step5_desc": "a home win, draw or away win in every game left, from the odds where there are any and a Poisson model where there aren’t",
        "step6_title": "10,000 seasons:",
        "step6_desc": "every remaining game played 10,000 times",
        "step7_title": "Final positions:",
        "step7_desc": "how often each team finished in each place",
        "about_title": "About me",
        "about_p1": "Hi, I’m <b>Victoria Friss de Kereki</b>, <b>Football Data Analyst</b> @ SkillCorner.",
        "about_p2": "The Football League Simulator is a personal project. It started as a fairly simple idea: take a league table, play the rest of the season thousands of times using calculated win/draw/loss probabilities, and see where every team ends up. It kept growing from there. Today it covers nine leagues, blends past results with betting odds, shows how every team’s chances move week by week, and updates itself twice a day.",
        "about_p3": "Read my analysis for SkillCorner on <a href=\"https://skillcorner.com/news-analysis\" target=\"_blank\">SkillCorner News &amp; Analysis</a>, and my personal projects, including how I build this Simulator, on <a href=\"https://medium.com/@vickyfrissdekereki\" target=\"_blank\">Medium</a>.",
        "about_cta": "Want to talk football data? Get in touch.",
        "footer": "© 2026 Victoria Friss de Kereki &middot; Built with Python & Streamlit",
    },
    "es": {
        "hero_title": "Simulador de Ligas de Fútbol",
        "hero_byline": "por Victoria Friss de Kereki",
        "hero_lead": "Cada partido que queda, jugado 10.000 veces.",
        "hero_description": "La probabilidad de cada equipo de terminar en cada posición, del título al descenso, a partir de resultados y cuotas de apuestas.",
        "loading_spinner": "Cargando datos de la simulación...",
        "data_not_ready": "⚠️ Los datos de la simulación aún no están listos. Vuelve a intentarlo más tarde.",
        "last_run": "Última ejecución de las simulaciones: {date} UTC",
        "ago_now": "hace un momento",
        "ago_minutes": "hace {n} min",
        "ago_hour": "hace 1 hora",
        "ago_hours": "hace {n} horas",
        "ago_day": "hace 1 día",
        "ago_days": "hace {n} días",
        "updated_ago": "Actualizado {ago}",
        "season_progress": "Jornada {md} de {total} · quedan {left}",
        "results_header": "Resultados de la Simulación: {league}",
        "table_caption": "Probabilidad de cada posición final, según 10.000 temporadas simuladas",
        "cell_tooltip": "{team}: {pct} de probabilidad de terminar {pos}",
        "last_games": "Últimos {n} partidos",
        "next_games": "Próximos {n} partidos",
        "next_game": "Próximo partido",
        "form_W": "G",
        "form_D": "E",
        "form_L": "P",
        "form_home": "L",
        "form_away": "V",
        "card_title_title": "Carrera por el título",
        "card_title_sub": "Probabilidad de ganar la liga",
        "card_title_sub_settled": "Decidido: el campeón",
        "card_race_title_ucl": "Carrera por la Champions League",
        "card_race_title_promotion": "Carrera por el ascenso directo",
        "card_race_title_libertadores": "Carrera por la Libertadores",
        "card_playoff_title": "Carrera por el playoff",
        "card_race_sub": "Top {n}: equipos cerca del corte",
        "card_race_sub_settled": "Decidido: estos son el top {n}",
        "card_rel_title": "Lucha por la permanencia",
        "card_rel_sub": "Riesgo de descenso ({first}–{last})",
        "card_rel_sub_playoff": "Descenso directo ({first}–{last})",
        "card_rel_sub_settled": "Decidido: descienden",
        "card_rel_sub_settled_playoff": "Decidido: descenso directo",
        "card_movers_title": "Mayores cambios",
        "card_movers_sub": "Cambios de la semana",
        "card_movers_sub_final": "Cambios de la última semana",
        "zone_ucl": "Champions League",
        "zone_top_maybe": "Posible 5.ª plaza de Champions League",
        "zone_promotion": "Ascenso",
        "zone_libertadores": "Libertadores",
        "zone_top_playoff": "Playoff de ascenso",
        "zone_rel_playoff": "Playoff de descenso",
        "zone_relegation": "Descenso",
        "zones_note": "Zonas según la posición actual",
        "card_show_more": "Ver más",
        "card_show_less": "Ver menos",
        "card_cutoff": "Corte: top {n}",
        "m_title": "Título",
        "m_top_ucl": "Top {n}",
        "m_top_promotion": "Ascenso directo",
        "m_top_libertadores": "Libertadores",
        "m_playoff": "Top {n}",
        "m_relegation": "Descenso",
        "delta_note": "▲▼ cambio en los últimos 7 días (desde el {date})",
        "delta_note_final": "▲▼ cambio en la última semana de la temporada (desde el {date})",
        "delta_tip": "Cambio desde el {date}",
        "trend_title": "Cómo han cambiado las probabilidades",
        "trend_sub": "La probabilidad de cada equipo tras cada actualización de esta temporada",
        "trend_teams": "Equipos",
        "md_short": "J",
        "no_games": "Sin partidos",
        "break_international": "Parón internacional",
        "break_world_cup": "Mundial 2026",
        "trend_empty": "Todavía no hay suficientes actualizaciones esta temporada para mostrar una tendencia.",
        "trend_date": "Fecha",
        "trend_team": "Equipo",
        "methodology_title": "Cómo funciona esta simulación",
        "methodology_intro": (
            "Esta simulación combina <b>resultados históricos</b> y <b>cuotas de las casas de apuestas</b> para estimar las probabilidades de resultado de cada partido.  "
            "Luego ejecuta <b>10.000 simulaciones de Monte Carlo</b> sobre todos los partidos restantes para calcular la probabilidad de que cada equipo termine en cada posición de la liga."
        ),
        "step1_title": "Clasificación:",
        "step1_desc": "la tabla actual, de <a href=\"https://www.espn.com/soccer/standings/_/league/ENG.1/season/2026\" target=\"_blank\">ESPN</a>",
        "step2_title": "Calendario:",
        "step2_desc": "resultados pasados y partidos que quedan, de la <a href=\"https://www.football-data.org/\" target=\"_blank\">API de Football-Data.org</a>",
        "step3_title": "Cuotas:",
        "step3_desc": "precios de las casas de apuestas de <a href=\"https://the-odds-api.com/\" target=\"_blank\">The Odds API</a>, sin su margen",
        "step4_title": "Fuerza de los equipos:",
        "step4_desc": "ataque y defensa de cada equipo según las cuotas de las últimas seis semanas. Los equipos con pocas cuotas se apoyan en los goles, y las cuotas de la temporada pasada se mantienen entre temporadas.",
        "step_home_title": "Ventaja de local:",
        "step_home_desc": "la diferencia de goles en casa y fuera propia de cada liga",
        "step5_title": "Probabilidades de partido:",
        "step5_desc": "victoria local, empate o victoria visitante en cada partido que queda, según las cuotas si las hay y un modelo de Poisson si no",
        "step6_title": "10.000 temporadas:",
        "step6_desc": "cada partido que queda, jugado 10.000 veces",
        "step7_title": "Posiciones finales:",
        "step7_desc": "cuántas veces terminó cada equipo en cada puesto",
        "about_title": "Sobre mí",
        "about_p1": "Hola, soy <b>Victoria Friss de Kereki</b>, <b>analista de datos de fútbol</b> @ SkillCorner.",
        "about_p2": "El Simulador de Ligas de Fútbol es un proyecto personal. Empezó como una idea bastante simple: tomar una tabla de liga, jugar el resto de la temporada miles de veces con probabilidades calculadas de victoria, empate y derrota, y ver dónde termina cada equipo. A partir de ahí no paró de crecer. Hoy cubre nueve ligas, combina resultados pasados con cuotas de apuestas, muestra cómo cambian las probabilidades de cada equipo semana a semana y se actualiza solo dos veces al día.",
        "about_p3": "Lee mis análisis para SkillCorner en <a href=\"https://skillcorner.com/news-analysis\" target=\"_blank\">SkillCorner News &amp; Analysis</a>, y mis proyectos personales, incluido cómo construyo este Simulador, en <a href=\"https://medium.com/@vickyfrissdekereki\" target=\"_blank\">Medium</a>.",
        "about_cta": "¿Quieres hablar de datos de fútbol? Escríbeme.",
        "footer": "© 2026 Victoria Friss de Kereki &middot; Hecho con Python y Streamlit",
    },
    "pt-BR": {
        "hero_title": "Simulador de Ligas de Futebol",
        "hero_byline": "por Victoria Friss de Kereki",
        "hero_lead": "Cada jogo que falta, disputado 10.000 vezes.",
        "hero_description": "A chance de cada time terminar em cada posição, do título ao rebaixamento, a partir de resultados e odds de apostas.",
        "loading_spinner": "Carregando dados da simulação...",
        "data_not_ready": "⚠️ Os dados da simulação ainda não estão prontos. Recarregue mais tarde.",
        "last_run": "Última execução das simulações: {date} UTC",
        "ago_now": "agora mesmo",
        "ago_minutes": "há {n} min",
        "ago_hour": "há 1 hora",
        "ago_hours": "há {n} horas",
        "ago_day": "há 1 dia",
        "ago_days": "há {n} dias",
        "updated_ago": "Atualizado {ago}",
        "season_progress": "Rodada {md} de {total} · faltam {left}",
        "results_header": "Resultados da Simulação: {league}",
        "table_caption": "Chance de cada posição final, com base em 10.000 temporadas simuladas",
        "cell_tooltip": "{team}: {pct} de chance de terminar em {pos}",
        "last_games": "Últimos {n} jogos",
        "next_games": "Próximos {n} jogos",
        "next_game": "Próximo jogo",
        "form_W": "V",
        "form_D": "E",
        "form_L": "D",
        "form_home": "C",
        "form_away": "F",
        "card_title_title": "Disputa pelo título",
        "card_title_sub": "Chance de ser campeão",
        "card_title_sub_settled": "Definido: o campeão",
        "card_race_title_ucl": "Disputa pela Champions League",
        "card_race_title_promotion": "Disputa pelo acesso direto",
        "card_race_title_libertadores": "Disputa pela Libertadores",
        "card_playoff_title": "Disputa pelo playoff",
        "card_race_sub": "Chance de top {n}, perto do corte",
        "card_race_sub_settled": "Definido: estes são o top {n}",
        "card_rel_title": "Luta contra o rebaixamento",
        "card_rel_sub": "Risco de rebaixamento ({first}–{last})",
        "card_rel_sub_playoff": "Rebaixamento direto ({first}–{last})",
        "card_rel_sub_settled": "Definido: rebaixados",
        "card_rel_sub_settled_playoff": "Definido: rebaixamento direto",
        "card_movers_title": "Maiores mudanças",
        "card_movers_sub": "Mudanças da semana",
        "card_movers_sub_final": "Mudanças da última semana",
        "zone_ucl": "Champions League",
        "zone_top_maybe": "Possível 5ª vaga na Champions League",
        "zone_promotion": "Acesso",
        "zone_libertadores": "Libertadores",
        "zone_top_playoff": "Playoff de acesso",
        "zone_rel_playoff": "Playoff de rebaixamento",
        "zone_relegation": "Rebaixamento",
        "zones_note": "Zonas com base na posição atual",
        "card_show_more": "Ver mais",
        "card_show_less": "Ver menos",
        "card_cutoff": "Corte: top {n}",
        "m_title": "Título",
        "m_top_ucl": "Top {n}",
        "m_top_promotion": "Acesso direto",
        "m_top_libertadores": "Libertadores",
        "m_playoff": "Top {n}",
        "m_relegation": "Rebaixamento",
        "delta_note": "▲▼ variação nos últimos 7 dias (desde {date})",
        "delta_note_final": "▲▼ variação na última semana da temporada (desde {date})",
        "delta_tip": "Variação desde {date}",
        "trend_title": "Como as chances mudaram",
        "trend_sub": "A chance de cada time após cada atualização desta temporada",
        "trend_teams": "Times",
        "md_short": "R",
        "no_games": "Sem jogos",
        "break_international": "Data FIFA",
        "break_world_cup": "Copa do Mundo 2026",
        "trend_empty": "Ainda não há atualizações suficientes nesta temporada para mostrar uma tendência.",
        "trend_date": "Data",
        "trend_team": "Time",
        "methodology_title": "Como esta simulação funciona",
        "methodology_intro": (
            "Esta simulação combina <b>resultados históricos</b> e <b>odds de apostas</b> para estimar as probabilidades de resultado de cada partida.  "
            "Em seguida, executa <b>10.000 simulações de Monte Carlo</b> para todas as partidas restantes, calculando a probabilidade de cada time terminar em cada posição da liga."
        ),
        "step1_title": "Classificação:",
        "step1_desc": "a tabela atual, da <a href=\"https://www.espn.com/soccer/standings/_/league/ENG.1/season/2026\" target=\"_blank\">ESPN</a>",
        "step2_title": "Calendário:",
        "step2_desc": "resultados anteriores e jogos que faltam, da <a href=\"https://www.football-data.org/\" target=\"_blank\">API do Football-Data.org</a>",
        "step3_title": "Odds:",
        "step3_desc": "preços das casas de apostas da <a href=\"https://the-odds-api.com/\" target=\"_blank\">The Odds API</a>, sem a margem",
        "step4_title": "Força dos times:",
        "step4_desc": "ataque e defesa de cada time pelas odds das últimas seis semanas. Times com poucas odds se apoiam nos gols, e as odds da temporada passada continuam valendo entre uma temporada e outra.",
        "step_home_title": "Vantagem de jogar em casa:",
        "step_home_desc": "a diferença de gols em casa e fora de cada liga",
        "step5_title": "Probabilidades de partida:",
        "step5_desc": "vitória do mandante, empate ou vitória do visitante em cada jogo que falta, pelas odds quando existem e por um modelo de Poisson quando não",
        "step6_title": "10.000 temporadas:",
        "step6_desc": "cada jogo que falta, disputado 10.000 vezes",
        "step7_title": "Posições finais:",
        "step7_desc": "quantas vezes cada time terminou em cada posição",
        "about_title": "Sobre mim",
        "about_p1": "Olá, sou <b>Victoria Friss de Kereki</b>, <b>analista de dados de futebol</b> @ SkillCorner.",
        "about_p2": "O Simulador de Ligas de Futebol é um projeto pessoal. Começou como uma ideia bem simples: pegar a tabela de uma liga, jogar o resto da temporada milhares de vezes com probabilidades calculadas de vitória, empate e derrota, e ver onde cada time termina. A partir daí, não parou de crescer. Hoje cobre nove ligas, combina resultados anteriores com odds de apostas, mostra como as chances de cada time mudam semana a semana e se atualiza sozinho duas vezes por dia.",
        "about_p3": "Leia minhas análises para a SkillCorner no <a href=\"https://skillcorner.com/news-analysis\" target=\"_blank\">SkillCorner News &amp; Analysis</a>, e meus projetos pessoais, incluindo como construo este Simulador, no <a href=\"https://medium.com/@vickyfrissdekereki\" target=\"_blank\">Medium</a>.",
        "about_cta": "Quer conversar sobre dados de futebol? Fale comigo.",
        "footer": "© 2026 Victoria Friss de Kereki &middot; Feito com Python e Streamlit",
    },
    "fr": {
        "hero_title": "Simulateur de Ligues de Football",
        "hero_byline": "par Victoria Friss de Kereki",
        "hero_lead": "Chaque match restant, joué 10 000 fois.",
        "hero_description": "Les chances de chaque équipe de terminer à chaque place, du titre à la relégation, à partir des résultats et des cotes des paris.",
        "loading_spinner": "Chargement des données de simulation...",
        "data_not_ready": "⚠️ Les données de simulation ne sont pas encore prêtes. Veuillez recharger plus tard.",
        "last_run": "Dernière exécution des simulations : {date} UTC",
        "ago_now": "à l'instant",
        "ago_minutes": "il y a {n} min",
        "ago_hour": "il y a 1 heure",
        "ago_hours": "il y a {n} heures",
        "ago_day": "il y a 1 jour",
        "ago_days": "il y a {n} jours",
        "updated_ago": "Mis à jour {ago}",
        "season_progress": "Journée {md} sur {total} · {left} à jouer",
        "results_header": "Résultats de la Simulation : {league}",
        "table_caption": "Probabilité de chaque place finale, sur 10 000 saisons simulées",
        "cell_tooltip": "{team} : {pct} de chances de finir {pos}",
        "last_games": "{n} derniers matchs",
        "next_games": "{n} prochains matchs",
        "next_game": "Prochain match",
        "form_W": "V",
        "form_D": "N",
        "form_L": "D",
        "form_home": "D",
        "form_away": "E",
        "card_title_title": "Course au titre",
        "card_title_sub": "Probabilité d’être champion",
        "card_title_sub_settled": "Décidé : le champion",
        "card_race_title_ucl": "Course à la Ligue des champions",
        "card_race_title_promotion": "Course à la montée directe",
        "card_race_title_libertadores": "Course à la Libertadores",
        "card_playoff_title": "Course aux barrages",
        "card_race_sub": "Top {n} : équipes près de la limite",
        "card_race_sub_settled": "Décidé : voici le top {n}",
        "card_rel_title": "Lutte pour le maintien",
        "card_rel_sub": "Risque de relégation ({first}–{last})",
        "card_rel_sub_playoff": "Relégation directe ({first}–{last})",
        "card_rel_sub_settled": "Décidé : relégués",
        "card_rel_sub_settled_playoff": "Décidé : relégation directe",
        "card_movers_title": "Plus grands changements",
        "card_movers_sub": "Écarts de la semaine",
        "card_movers_sub_final": "Écarts de la dernière semaine",
        "zone_ucl": "Ligue des champions",
        "zone_top_maybe": "Possible 5e place en Ligue des champions",
        "zone_promotion": "Montée",
        "zone_libertadores": "Libertadores",
        "zone_top_playoff": "Barrages de montée",
        "zone_rel_playoff": "Barrage de relégation",
        "zone_relegation": "Relégation",
        "zones_note": "Zones selon le classement actuel",
        "card_show_more": "Voir plus",
        "card_show_less": "Voir moins",
        "card_cutoff": "Limite : top {n}",
        "m_title": "Titre",
        "m_top_ucl": "Top {n}",
        "m_top_promotion": "Montée directe",
        "m_top_libertadores": "Libertadores",
        "m_playoff": "Top {n}",
        "m_relegation": "Relégation",
        "delta_note": "▲▼ évolution sur les 7 derniers jours (depuis le {date})",
        "delta_note_final": "▲▼ évolution sur la dernière semaine de la saison (depuis le {date})",
        "delta_tip": "Évolution depuis le {date}",
        "trend_title": "L’évolution des probabilités",
        "trend_sub": "Les chances de chaque équipe après chaque mise à jour de la saison",
        "trend_teams": "Équipes",
        "md_short": "J",
        "no_games": "Pas de matchs",
        "break_international": "Trêve internationale",
        "break_world_cup": "Coupe du monde 2026",
        "trend_empty": "Pas encore assez de mises à jour cette saison pour afficher une tendance.",
        "trend_date": "Date",
        "trend_team": "Équipe",
        "methodology_title": "Comment fonctionne cette simulation",
        "methodology_intro": (
            "Cette simulation combine <b>résultats historiques</b> et <b>cotes des paris</b> pour estimer les probabilités de résultat des matchs.  "
            "Elle exécute ensuite <b>10 000 simulations de Monte-Carlo</b> pour tous les matchs restants afin de calculer la probabilité que chaque équipe termine à chaque place du classement."
        ),
        "step1_title": "Classement :",
        "step1_desc": "le classement actuel, d’<a href=\"https://www.espn.com/soccer/standings/_/league/ENG.1/season/2026\" target=\"_blank\">ESPN</a>",
        "step2_title": "Calendrier :",
        "step2_desc": "résultats passés et matchs restants, via l’<a href=\"https://www.football-data.org/\" target=\"_blank\">API Football-Data.org</a>",
        "step3_title": "Cotes :",
        "step3_desc": "les cotes des bookmakers de <a href=\"https://the-odds-api.com/\" target=\"_blank\">The Odds API</a>, sans leur marge",
        "step4_title": "Force des équipes :",
        "step4_desc": "l’attaque et la défense de chaque équipe, d’après les cotes des six dernières semaines. Les équipes peu cotées s’appuient sur les buts, et les cotes de la saison passée sont conservées d’une saison à l’autre.",
        "step_home_title": "Avantage du terrain :",
        "step_home_desc": "l’écart de buts domicile-extérieur propre à chaque championnat",
        "step5_title": "Probabilités de match :",
        "step5_desc": "victoire à domicile, nul ou victoire à l’extérieur pour chaque match restant, d’après les cotes quand il y en a, sinon un modèle de Poisson",
        "step6_title": "10 000 saisons :",
        "step6_desc": "chaque match restant, joué 10 000 fois",
        "step7_title": "Positions finales :",
        "step7_desc": "combien de fois chaque équipe a fini à chaque place",
        "about_title": "À propos de moi",
        "about_p1": "Bonjour, je suis <b>Victoria Friss de Kereki</b>, <b>analyste de données football</b> @ SkillCorner.",
        "about_p2": "Le Simulateur de Ligues de Football est un projet personnel. Au départ, l’idée était assez simple : prendre un classement, jouer le reste de la saison des milliers de fois avec des probabilités calculées de victoire, nul et défaite, et voir où finit chaque équipe. Il n’a pas cessé de grandir depuis. Aujourd’hui, il couvre neuf championnats, combine les résultats passés et les cotes des paris, montre comment les chances de chaque équipe évoluent semaine après semaine et se met à jour tout seul deux fois par jour.",
        "about_p3": "Lisez mes analyses pour SkillCorner sur <a href=\"https://skillcorner.com/news-analysis\" target=\"_blank\">SkillCorner News &amp; Analysis</a>, et mes projets personnels, dont la construction de ce Simulateur, sur <a href=\"https://medium.com/@vickyfrissdekereki\" target=\"_blank\">Medium</a>.",
        "about_cta": "Envie de parler de données football ? Écrivez-moi.",
        "footer": "© 2026 Victoria Friss de Kereki &middot; Créé avec Python et Streamlit",
    },
    "it": {
        "hero_title": "Simulatore di Campionati di Calcio",
        "hero_byline": "di Victoria Friss de Kereki",
        "hero_lead": "Ogni partita rimanente, giocata 10.000 volte.",
        "hero_description": "Le probabilità di ogni squadra di finire in ogni posizione, dal titolo alla retrocessione, calcolate da risultati e quote delle scommesse.",
        "loading_spinner": "Caricamento dei dati della simulazione...",
        "data_not_ready": "⚠️ I dati della simulazione non sono ancora pronti. Ricarica più tardi.",
        "last_run": "Ultima esecuzione delle simulazioni: {date} UTC",
        "ago_now": "proprio ora",
        "ago_minutes": "{n} min fa",
        "ago_hour": "1 ora fa",
        "ago_hours": "{n} ore fa",
        "ago_day": "1 giorno fa",
        "ago_days": "{n} giorni fa",
        "updated_ago": "Aggiornato {ago}",
        "season_progress": "Giornata {md} di {total} · {left} da giocare",
        "results_header": "Risultati della Simulazione: {league}",
        "table_caption": "Probabilità di ogni posizione finale, su 10.000 stagioni simulate",
        "cell_tooltip": "{team}: {pct} di probabilità di finire {pos}",
        "last_games": "Ultime {n} partite",
        "next_games": "Prossime {n} partite",
        "next_game": "Prossima partita",
        "form_W": "V",
        "form_D": "N",
        "form_L": "P",
        "form_home": "C",
        "form_away": "T",
        "card_title_title": "Corsa al titolo",
        "card_title_sub": "Probabilità di vincere il campionato",
        "card_title_sub_settled": "Deciso: ecco la squadra campione",
        "card_race_title_ucl": "Corsa alla Champions League",
        "card_race_title_promotion": "Corsa alla promozione diretta",
        "card_race_title_libertadores": "Corsa alla Libertadores",
        "card_playoff_title": "Corsa ai playoff",
        "card_race_sub": "Probabilità di top {n}, attorno al limite",
        "card_race_sub_settled": "Deciso: ecco le prime {n}",
        "card_rel_title": "Lotta per la salvezza",
        "card_rel_sub": "Probabilità di retrocessione ({first}–{last})",
        "card_rel_sub_playoff": "Retrocessione diretta ({first}–{last})",
        "card_rel_sub_settled": "Deciso: retrocesse",
        "card_rel_sub_settled_playoff": "Deciso: retrocessione diretta",
        "card_movers_title": "Maggiori variazioni",
        "card_movers_sub": "Le variazioni più grandi della settimana",
        "card_movers_sub_final": "Le variazioni più grandi dell’ultima settimana",
        "zone_ucl": "Champions League",
        "zone_top_maybe": "Possibile 5º posto in Champions League",
        "zone_promotion": "Promozione",
        "zone_libertadores": "Libertadores",
        "zone_top_playoff": "Playoff promozione",
        "zone_rel_playoff": "Spareggio salvezza",
        "zone_relegation": "Retrocessione",
        "zones_note": "Zone in base alla posizione attuale",
        "card_show_more": "Mostra di più",
        "card_show_less": "Mostra meno",
        "card_cutoff": "Limite: top {n}",
        "m_title": "Titolo",
        "m_top_ucl": "Top {n}",
        "m_top_promotion": "Promozione diretta",
        "m_top_libertadores": "Libertadores",
        "m_playoff": "Top {n}",
        "m_relegation": "Retrocessione",
        "delta_note": "▲▼ variazione negli ultimi 7 giorni (dal {date})",
        "delta_note_final": "▲▼ variazione nell’ultima settimana della stagione (dal {date})",
        "delta_tip": "Variazione dal {date}",
        "trend_title": "Come sono cambiate le probabilità",
        "trend_sub": "Le probabilità di ogni squadra dopo ogni aggiornamento della stagione",
        "trend_teams": "Squadre",
        "md_short": "G",
        "no_games": "Nessuna partita",
        "break_international": "Sosta per le nazionali",
        "break_world_cup": "Mondiali 2026",
        "trend_empty": "Non ci sono ancora abbastanza aggiornamenti in questa stagione per mostrare un andamento.",
        "trend_date": "Data",
        "trend_team": "Squadra",
        "methodology_title": "Come funziona questa simulazione",
        "methodology_intro": (
            "Questa simulazione combina <b>risultati storici</b> e <b>quote delle scommesse</b> per stimare le probabilità dei risultati delle partite.  "
            "Poi esegue <b>10.000 simulazioni Monte Carlo</b> di tutte le partite rimanenti per calcolare la probabilità che ogni squadra finisca in ogni posizione della classifica."
        ),
        "step1_title": "Classifica:",
        "step1_desc": "la classifica attuale, da <a href=\"https://www.espn.com/soccer/standings/_/league/ENG.1/season/2026\" target=\"_blank\">ESPN</a>",
        "step2_title": "Calendario:",
        "step2_desc": "risultati passati e partite rimanenti, dall’<a href=\"https://www.football-data.org/\" target=\"_blank\">API di Football-Data.org</a>",
        "step3_title": "Quote:",
        "step3_desc": "le quote dei bookmaker da <a href=\"https://the-odds-api.com/\" target=\"_blank\">The Odds API</a>, senza il loro margine",
        "step4_title": "Forza delle squadre:",
        "step4_desc": "attacco e difesa di ogni squadra, dalle quote delle ultime sei settimane. Le squadre poco quotate si basano sui gol, e le quote della stagione passata restano valide da una stagione all’altra.",
        "step_home_title": "Fattore campo:",
        "step_home_desc": "lo scarto di gol casa-trasferta proprio di ogni campionato",
        "step5_title": "Probabilità delle partite:",
        "step5_desc": "vittoria in casa, pareggio o vittoria in trasferta in ogni partita rimanente, dalle quote se ci sono, altrimenti da un modello di Poisson",
        "step6_title": "10.000 stagioni:",
        "step6_desc": "ogni partita rimanente, giocata 10.000 volte",
        "step7_title": "Posizioni finali:",
        "step7_desc": "quante volte ogni squadra è finita in ogni posizione",
        "about_title": "Chi Sono",
        "about_p1": "Ciao, sono <b>Victoria Friss de Kereki</b>, <b>analista di dati calcistici</b> @ SkillCorner.",
        "about_p2": "Il Simulatore di Campionati di Calcio è un progetto personale. È nato da un’idea piuttosto semplice: prendere una classifica, giocare il resto della stagione migliaia di volte con probabilità calcolate di vittoria, pareggio e sconfitta, e vedere dove finisce ogni squadra. Da lì non ha smesso di crescere. Oggi copre nove campionati, combina i risultati passati con le quote delle scommesse, mostra come cambiano le probabilità di ogni squadra settimana dopo settimana e si aggiorna da solo due volte al giorno.",
        "about_p3": "Leggi le mie analisi per SkillCorner su <a href=\"https://skillcorner.com/news-analysis\" target=\"_blank\">SkillCorner News &amp; Analysis</a>, e i miei progetti personali, compreso come costruisco questo Simulatore, su <a href=\"https://medium.com/@vickyfrissdekereki\" target=\"_blank\">Medium</a>.",
        "about_cta": "Vuoi parlare di dati sul calcio? Scrivimi.",
        "footer": "© 2026 Victoria Friss de Kereki &middot; Realizzato con Python e Streamlit",
    },
}

# First visit opens in the language from the link (?lang=es), else the
# browser's own language (e.g. "pt-BR", "es-AR", "fr-FR", "it-IT") when it's one we
# have, else English; the switcher still works.
if "lang" not in st.session_state:
    url_lang = st.query_params.get("lang")
    browser_lang = (st.context.locale or "").lower()
    st.session_state.lang = url_lang if url_lang in TRANSLATIONS else next(
        (code for prefix, code in [("es", "es"), ("fr", "fr"), ("it", "it"), ("pt", "pt-BR")] if browser_lang.startswith(prefix)),
        "en",
    )

# Light unless the visitor picks dark with the switch next to the languages
# (or opens a link with ?theme=dark), so nobody gets dark mode by accident.
if "theme" not in st.session_state:
    st.session_state.theme = "dark" if st.query_params.get("theme") == "dark" else "light"

def t(key, **kwargs):
    text = TRANSLATIONS[st.session_state.lang][key]
    return text.format(**kwargs) if kwargs else text

def format_time_ago(run_dt):
    # "6 hours ago" next to the exact run time, so freshness reads at a glance
    minutes = int((datetime.now(timezone.utc) - run_dt).total_seconds() // 60)
    if minutes < 1:
        return t("ago_now")
    if minutes < 60:
        return t("ago_minutes", n=minutes)
    hours = minutes // 60
    if hours < 24:
        return t("ago_hour") if hours == 1 else t("ago_hours", n=hours)
    days = hours // 24
    return t("ago_day") if days == 1 else t("ago_days", n=days)

def format_run_date(run_dt, lang):
    # Each language's date order/particles are real grammar, not just translated
    # words -- "9 de septiembre de 2026" and "9 septembre 2026" aren't the same
    # shape as "09 September 2026", and Spanish/French/Portuguese don't
    # capitalise month names in running text the way English does.
    day = run_dt.day
    time_str = run_dt.strftime("%H:%M")
    if lang == "en":
        month = MONTH_NAMES[lang][run_dt.month - 1]
        return f"{day:02d} {month} {run_dt.year}, {time_str}"
    month = MONTH_NAMES[lang][run_dt.month - 1].lower()
    if lang in ("fr", "it"):
        return f"{day} {month} {run_dt.year}, {time_str}"
    return f"{day} de {month} de {run_dt.year}, {time_str}"

# -------------------------------
# 3️⃣ HELPER FUNCTIONS FOR STYLING

greens = plt.cm.Greens
green_cmap = LinearSegmentedColormap.from_list(
    "Greens_soft",
    greens(np.linspace(0.05, 0.65, 256))
)

mid_pct = 0.14
max_pct = 0.75

def zero_style(val):
    return "background-color: white !important;" if val < 1 else ""

def color_scale(val, mid=mid_pct, max_val=max_pct):
    if val >= max_val:
        return 1.0
    elif val <= mid:
        return val / mid * 0.5
    else:
        return 0.5 + (val - mid) / (max_val - mid) * 0.5


# Table zones per league, by position: "top" is the Champions League (or
# Libertadores / automatic promotion) places, the rest are play-off and
# relegation spots. Formats as of 2026/27 -- edit here if a competition changes.
# "top_maybe" is a possible extra Champions League place: UEFA gives one to the
# two countries with the best European results that season (Italy + Germany
# for 2024/25, England + Spain for 2025/26), only settled once the season ends,
# so it's marked for the four leagues that keep winning it.
LEAGUE_ZONES = {
    "premierleague_england": {"top": (1, 4), "top_kind": "ucl", "top_maybe": (5, 5), "relegation": (18, 20)},
    "championship_england": {"top": (1, 2), "top_kind": "promotion", "top_playoff": (3, 6), "relegation": (22, 24)},
    "seriea_italy": {"top": (1, 4), "top_kind": "ucl", "top_maybe": (5, 5), "relegation": (18, 20)},
    "laliga_spain": {"top": (1, 4), "top_kind": "ucl", "top_maybe": (5, 5), "relegation": (18, 20)},
    "bundesliga_germany": {"top": (1, 4), "top_kind": "ucl", "top_maybe": (5, 5), "rel_playoff": (16, 16), "relegation": (17, 18)},
    "ligue1_france": {"top": (1, 4), "top_kind": "ucl", "rel_playoff": (16, 16), "relegation": (17, 18)},
    "eredivisie_netherlands": {"top": (1, 2), "top_kind": "ucl", "rel_playoff": (16, 16), "relegation": (17, 18)},
    "primeiraliga_portugal": {"top": (1, 2), "top_kind": "ucl", "rel_playoff": (16, 16), "relegation": (17, 18)},
    "seriea_brazil": {"top": (1, 4), "top_kind": "libertadores", "relegation": (17, 20)},
}
ZONE_COLORS = {"top": "#2E7D32", "top_maybe": "#A5D6A7", "top_playoff": "#81C784", "rel_playoff": "#F0A04B", "relegation": "#D84343"}

def zone_for_pos(pos, zones):
    for zone in ZONE_COLORS:
        if zone in zones and zones[zone][0] <= pos <= zones[zone][1]:
            return zone
    return None

def style_probabilities_table(df, column_labels=None, zones=None):
    display_df = df.copy()

    # -------------------------------
    # SAFE CLEANING ONLY (non-destructive)
    # remove accidental index columns ONLY if they exist
    display_df = display_df.loc[:, ~display_df.columns.astype(str).str.match(r"^(index|Unnamed.*|level_0)$")]

    # DO NOT reset index unless it's actually needed
    display_df = display_df.reset_index(drop=True)

    # Column headers are localised for display only -- position/team/games/points
    # columns are renamed here, after the frame's real "POS"/"TEAM"/"GP"/"PTS"
    # names (set upstream from the pickled simulation output) have already done
    # their job everywhere else in the app.
    column_labels = column_labels or {"POS": "POS", "TEAM": "TEAM", "GP": "GP", "GD": "GD", "PTS": "PTS"}
    display_df = display_df.rename(columns=column_labels)
    display_df[column_labels["TEAM"]] = display_df[column_labels["TEAM"]].map(short_name)
    # GD shown as text with a true minus sign ("−4"); the underlying data (and the CSV) stays numeric
    if column_labels.get("GD") in display_df.columns:
        display_df[column_labels["GD"]] = display_df[column_labels["GD"]].map(lambda v: "" if pd.isna(v) else str(int(v)).replace("-", "\u2212"))
    if column_labels.get("W") in display_df.columns:
        display_df[column_labels["W"]] = display_df[column_labels["W"]].map(lambda v: "" if pd.isna(v) else str(int(v)))

    # -------------------------------
    # TEXT / NUMERIC SPLIT
    text_cols = [column_labels[c] for c in ["POS", "TEAM", "GP", "W", "GD", "PTS"] if column_labels.get(c) in display_df.columns]
    n_lead = len(text_cols)   # the frozen columns: 5, or 6 where wins are shown too
    num_cols = display_df.columns.difference(text_cols)

    vmax = max(display_df[num_cols].max().max(), 1) if not display_df[num_cols].empty else 1
    color_data = display_df[num_cols].divide(vmax).apply(lambda s: s.map(color_scale)) * vmax

    styled = (
        display_df.style
        .background_gradient(cmap=green_cmap, vmin=0, vmax=vmax, gmap=color_data, axis=None)
        .map(zero_style, subset=num_cols)
        .format({col: "{:.2f}%" for col in num_cols})
        .set_properties(subset=[c for c in text_cols if c not in (column_labels["TEAM"], column_labels["PTS"])], **{
            "text-align":"center","font-family":"Inter, Roboto, Arial, sans-serif",
            "font-size":"12px","font-weight":"500","color":"#555","white-space":"nowrap",
            "font-variant-numeric":"tabular-nums"
        })
        # Points are what people read first in a league table: bold, full black
        .set_properties(subset=[column_labels["PTS"]], **{
            "text-align":"center","font-family":"Inter, Roboto, Arial, sans-serif",
            "font-size":"12px","font-weight":"800","color":"#000","white-space":"nowrap",
            "font-variant-numeric":"tabular-nums"
        })
        .set_properties(subset=[column_labels["TEAM"]], **{
            "text-align":"left","font-family":"Inter, Roboto, Arial, sans-serif",
            "font-size":"12px","font-weight":"600","color":"#000","white-space":"nowrap"
        })
        # nowrap so a percentage never splits over two lines ("98.18" / "%"),
        # whatever the screen width, zoom or fallback font
        .set_properties(subset=num_cols, **{
            "text-align":"center","font-family":"Inter, Roboto, Arial, sans-serif",
            "font-size":"12px","font-weight":"500","color":"#000",
            "font-variant-numeric":"tabular-nums","white-space":"nowrap"
        })
        .hide(axis="index")
        .set_table_styles([
            {"selector": "th", "props":[("background-color","#dfeee2"),("color","#333"),
                                        ("text-align","center"),
                                        ("font-family","Inter, Roboto, Arial, sans-serif"),
                                        ("font-size","13px"),("font-weight","600")]},
            {"selector": "tr", "props":[("height","25px")]},
            {"selector": f"th:nth-child({n_lead}), td:nth-child({n_lead})", "props":[("border-right","2px solid #999")]},
            {"selector": f"th:nth-child({n_lead})", "props":[("font-weight","800"),("color","#000")]},
            {"selector": f"td:nth-child(-n+{n_lead})", "props":[("border-bottom","1px solid #ccc")]},
            {"selector": f"tr:nth-child(odd) td:nth-child(-n+{n_lead})", "props":[("background-color","#f9f9f9")]},
            {"selector": f"tr:nth-child(even) td:nth-child(-n+{n_lead})", "props":[("background-color","#f2f2f2")]},
            # Row hover: a translucent green wash over the *entire* row, via
            # box-shadow rather than background-color. box-shadow paints as its
            # own layer on top of whatever background is already there
            # (including the percentage cells' inline gradient colour) and
            # blends with it via alpha, so it tints/enhances the existing
            # colour instead of replacing it -- and needs no !important, since
            # it isn't competing with that inline style at all (different
            # property, no specificity fight). A flat background-color
            # override was tried first: full visibility everywhere, but it
            # blanked out the real gradient colour for the hovered row.
            {"selector": "tbody tr:hover td", "props":[("box-shadow","inset 0 0 0 999px rgba(46,125,50,0.18)")]},
        ])
    )

    # Zone stripe down the left edge of the POS cell, painted as a background
    # image rather than a border: a border would add width and throw off the
    # frozen columns' fixed widths/sticky offsets, and a box-shadow would be
    # wiped out by the row-hover box-shadow above.
    if zones:
        def zone_stripe(pos):
            zone = zone_for_pos(pos, zones)
            return f"background-image: linear-gradient(to right, {ZONE_COLORS[zone]} 4px, transparent 4px);" if zone else ""
        styled = styled.map(zone_stripe, subset=[column_labels["POS"]])

    return styled, num_cols

def ordinal(n, lang):
    if lang == "en":
        return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"
    if lang == "fr":
        return "1er" if n == 1 else f"{n}e"
    return f"{n}.º" if lang == "es" else f"{n}º"

def add_cell_tooltips(table_html, df, form=None, upcoming=None):
    # Hover text on each percentage ("Chelsea: 37.70% chance of finishing 4th").
    # A styled span inside the cell, shown instantly on hover by CSS -- the
    # browser's own title tooltips need the mouse held still for ~1s and often
    # never appeared. Styler gives every cell an id ending "_row{r}_col{c}";
    # the columns after POS..PTS are the finishing positions, in df's order. The
    # top rows' tips open below the cell and the right half's open leftwards,
    # so the table's scroll box doesn't cut them off.
    n_lead = df.columns.get_loc("PTS") + 1
    pos_cols = list(df.columns[n_lead:])
    def with_tip(m):
        r, c = int(m.group(2)), int(m.group(3))
        # Team name: its next three games and last five results. Top half of the
        # table opens below the row, bottom half above, so the taller box stays
        # in the table.
        team = df.iloc[r]["TEAM"] if c == 1 else None
        if team and ((form or {}).get(team) or (upcoming or {}).get(team)):
            games = (form or {}).get(team, [])
            # Date on every line and the newest row highlighted, so the order
            # (newest first) is obvious without reading the heading
            rows = "".join(
                f'<span class="form-game{" latest" if k == 0 else ""}">'
                f'<span class="form-date">{date.day} {SHORT_MONTHS[st.session_state.lang][date.month - 1]}</span>'
                f'<span class="form-chip {res}">{t("form_" + res)}</span>'
                f'<span class="form-score">{gf}\u2013{ga}</span>'
                f'<span>{html.escape(short_name(opp))} ({t("form_home") if home else t("form_away")})</span></span>'
                for k, (res, gf, ga, opp, home, date) in enumerate(games)
            )
            # Next games above the last ones, soonest first
            nxt = (upcoming or {}).get(team, [])
            next_rows = "".join(
                f'<span class="form-game">'
                f'<span class="form-date">{date.day} {SHORT_MONTHS[st.session_state.lang][date.month - 1]}</span>'
                f'<span>{html.escape(short_name(opp))} ({t("form_home") if home else t("form_away")})</span></span>'
                for opp, home, date in nxt
            )
            parts = (f'<span class="form-title">{t("next_game") if len(nxt) == 1 else t("next_games", n=len(nxt))}</span>{next_rows}' if nxt else "")
            parts += (f'<span class="form-title{" later" if nxt else ""}">{t("last_games", n=len(games))}</span>{rows}' if games else "")
            place = " tip-below" if r < len(df) / 2 else ""
            return (f'{m.group(1)} class="{m.group(4)} has-tip team-tip{place}">{m.group(5)}'
                    f'<span class="cell-tip">{parts}</span></td>')
        if c < n_lead:
            return m.group(0)
        text = t("cell_tooltip", team=short_name(df.iloc[r]["TEAM"]), pct=f"{df.iloc[r, c]:.2f}%",
                 pos=ordinal(int(pos_cols[c - n_lead]), st.session_state.lang))
        classes = "has-tip" + (" tip-below" if r < 2 else "") + (" tip-left" if c - n_lead >= len(pos_cols) / 2 else "")
        return f'{m.group(1)} class="{m.group(4)} {classes}">{m.group(5)}<span class="cell-tip">{html.escape(text)}</span></td>'
    return re.sub(r'(<td id="T_\w+_row(\d+)_col(\d+)") class="([^"]*)"\s*>([^<]*)</td>', with_tip, table_html)

# -------------------------------
# 4️⃣ CACHE SIMULATION DATA LOADING

@st.cache_data(ttl=0, show_spinner=False)
def load_simulation_data():
    pct_file = "data/precomputed_pos_pct.pkl"
    timeout = 10
    start_time = time.time()
    while not os.path.exists(pct_file) and time.time() - start_time < timeout:
        time.sleep(0.5)
    if not os.path.exists(pct_file):
        return {}
    try:
        with open(pct_file, "rb") as f:
            return pickle.load(f)
    except Exception:
        return {}

@st.cache_resource(show_spinner=False)
def load_dataset_processing():
    # The pipeline's own module, for its team-name mappings and season start dates
    import importlib.util
    spec = importlib.util.spec_from_file_location("dataset_processing", "2_dataset_processing.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

@st.cache_data(show_spinner=False)
def load_recent_form(league, data_version, n=5):
    # data_version is the data's last-updated time: it only keys the cache, so
    # a data update shows on the next page load instead of waiting out a TTL.
    # Each team's last n league games this season, newest first, as
    # {team: [(result, goals_for, goals_against, opponent, is_home, date), ...]}.
    # Results files use football-data.org names ("Arsenal FC"), mapped to the
    # table's names the same way the pipeline does.
    try:
        dp = load_dataset_processing()
        files = [f for f in os.listdir("data") if f.startswith(f"past_{league}_") and f.endswith(".csv")]
        df = pd.concat([pd.read_csv(f"data/{f}") for f in files])
        df = df[df["status"] == "FINISHED"].dropna(subset=["homeGoals", "awayGoals"])
        df = df.drop_duplicates(subset=["utcDate", "homeTeam", "awayTeam"])
        df["utcDate"] = pd.to_datetime(df["utcDate"], utc=True, errors="coerce")
        df = df[df["utcDate"] >= dp.SEASON_START_DATES[league]].sort_values("utcDate", ascending=False)
        df[["homeTeam", "awayTeam"]] = df[["homeTeam", "awayTeam"]].replace(dp.mappings.get(league, {}))
    except Exception:
        return {}
    form = {}
    for row in df.itertuples():
        hg, ag = int(row.homeGoals), int(row.awayGoals)
        for team, opp, gf, ga, home in [(row.homeTeam, row.awayTeam, hg, ag, True), (row.awayTeam, row.homeTeam, ag, hg, False)]:
            games = form.setdefault(team, [])
            if len(games) < n:
                games.append(("W" if gf > ga else "D" if gf == ga else "L", gf, ga, opp, home, row.utcDate))
    return form

@st.cache_data(show_spinner=False)
def load_next_games(league, data_version, n=3):
    # Each team's next n league games, soonest first, as
    # {team: [(opponent, is_home, date), ...]}, from the fixtures saved with
    # the data (football-data.org names, mapped like the results above).
    # Every game not yet in the saved results counts, even one that has already
    # kicked off: until the next data update it is still to play in the table
    # and the simulations, and it isn't in the last results either.
    try:
        dp = load_dataset_processing()
        df = pd.read_csv(f"data/fixtures_{league}.csv")
        past = pd.concat([pd.read_csv(f"data/{f}") for f in os.listdir("data")
                          if f.startswith(f"past_{league}_") and f.endswith(".csv")])
        df["utcDate"] = pd.to_datetime(df["utcDate"], utc=True, errors="coerce")
        past = past[pd.to_datetime(past["utcDate"], utc=True, errors="coerce") >= dp.SEASON_START_DATES[league]]
        played = set(zip(past["homeTeam"], past["awayTeam"]))
        df = df[[(h, a) not in played for h, a in zip(df["homeTeam"], df["awayTeam"])]].sort_values("utcDate")
        df[["homeTeam", "awayTeam"]] = df[["homeTeam", "awayTeam"]].replace(dp.mappings.get(league, {}))
    except Exception:
        return {}
    upcoming = {}
    for row in df.itertuples():
        for team, opp, home in [(row.homeTeam, row.awayTeam, True), (row.awayTeam, row.homeTeam, False)]:
            games = upcoming.setdefault(team, [])
            if len(games) < n:
                games.append((opp, home, row.utcDate))
    return upcoming

# Every run also saves its full result in data/simulations/<run time>/
# <league>_simulation.csv: one column per team, one row per finishing
# position, counts out of 10,000. Those runs are the history behind the
# "change in the last 7 days" arrows and the season trend chart.
SNAPSHOT_NAME = re.compile(r"^\d{8}_\d{6}$")

def league_metrics(league):
    """{metric: (first, last position)} tracked over time for a league."""
    zones = LEAGUE_ZONES.get(league)
    if not zones:
        return {}
    metrics = {"title": (1, 1), "top": zones["top"]}
    if "top_playoff" in zones:
        metrics["playoff"] = (1, zones["top_playoff"][1])
    metrics["relegation"] = zones["relegation"]
    return metrics

@st.cache_data(show_spinner=False)
def load_history(league, data_version):
    # data_version only keys the cache, like load_recent_form. One row per
    # day (that day's last run), team and metric, this season only.
    metrics = league_metrics(league)
    columns = ["day", "team", "metric", "pct"]
    try:
        season_start = load_dataset_processing().SEASON_START_DATES[league].tz_convert(None)
    except Exception:
        return pd.DataFrame(columns=columns)
    if not metrics:
        return pd.DataFrame(columns=columns)
    # data/simulations_rebuilt holds the season's earlier runs re-run with the
    # current model (see its README), so the whole line comes from one model:
    # where a day has a rebuilt run, it's used instead of the original
    runs = {}
    for folder in ["data/simulations", "data/simulations_rebuilt"]:
        if not os.path.isdir(folder):
            continue
        days = {}
        for snap in sorted(os.listdir(folder)):
            if not SNAPSHOT_NAME.match(snap):
                continue
            when = datetime.strptime(snap, "%Y%m%d_%H%M%S")
            path = f"{folder}/{snap}/{league}_simulation.csv"
            if when < season_start or not os.path.exists(path):
                continue
            days[when.date()] = path   # later runs on the same day overwrite earlier ones
        runs.update(days)
    frames, ended = [], False
    for day, path in sorted(runs.items()):
        try:
            counts = pd.read_csv(path)
        except Exception:
            continue
        if counts.empty:
            continue
        # A finished league is saved as its final table instead of counts:
        # each team finishes in its final position, so 100% there, 0% elsewhere.
        # The line ends at the first of these, the day the league ended.
        if ended:
            break
        if "TEAM" in counts.columns:
            ended = True
            final = counts.set_index("TEAM")["POS"].astype(int)
            counts = pd.DataFrame({team: (np.arange(1, len(final) + 1) == pos).astype(float)
                                   for team, pos in final.items()})
        pct = counts.div(counts.sum(axis=0), axis=1) * 100
        for metric, (first, last) in metrics.items():
            chance = pct.iloc[first - 1:last].sum()
            frames.append(pd.DataFrame({"day": pd.Timestamp(day), "team": chance.index, "metric": metric, "pct": chance.values}))
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame(columns=columns)

@st.cache_data(show_spinner=False)
def load_match_days(league, data_version, rounds_only=False):
    # Days with at least one league game this season, from the saved results.
    # rounds_only leaves out catch-up games: a game from a matchday well behind
    # the rounds played around it (Brazil played two rearranged matchday-21
    # games on 2 and 3 October, in the middle of the international break).
    try:
        season_start = load_dataset_processing().SEASON_START_DATES[league].tz_convert(None)
        files = [f for f in os.listdir("data") if f.startswith(f"past_{league}_") and f.endswith(".csv")]
        df = pd.concat([pd.read_csv(f"data/{f}", usecols=["utcDate", "matchday"]) for f in files])
    except Exception:
        return set()
    df["day"] = pd.to_datetime(df["utcDate"], utc=True, errors="coerce").dt.tz_convert(None).dt.normalize()
    df = df[df["day"] >= season_start].dropna(subset=["day"])
    if rounds_only and df["matchday"].notna().any():
        around = [df.loc[(df["day"] - d).abs() <= pd.Timedelta(days=7), "matchday"].median() for d in df["day"]]
        df = df[~(df["matchday"] < pd.Series(around, index=df.index) - 2)]
    return set(df["day"])

# Why a league stops: FIFA's international windows (from 2026 the September
# and October windows are one long break) and the 2026 World Cup
WORLD_CUP_2026 = (pd.Timestamp("2026-06-11"), pd.Timestamp("2026-07-19"))
INTERNATIONAL_WINDOWS = [
    (pd.Timestamp("2026-03-23"), pd.Timestamp("2026-03-31")),
    (pd.Timestamp("2026-09-21"), pd.Timestamp("2026-10-06")),
    (pd.Timestamp("2026-11-09"), pd.Timestamp("2026-11-17")),
    (pd.Timestamp("2027-03-22"), pd.Timestamp("2027-03-30")),
]

# Domestic cup rounds that stopped a league for a weekend, named as the cup is
CUP_ROUNDS = {
    "primeiraliga_portugal": [(pd.Timestamp("2026-10-14"), pd.Timestamp("2026-10-18"), "Taça de Portugal")],
}

def break_reason(start, end, league):
    overlaps = lambda window: start <= window[1] and end >= window[0]
    if overlaps(WORLD_CUP_2026):
        return t("break_world_cup")
    if any(overlaps(w) for w in INTERNATIONAL_WINDOWS):
        return t("break_international")
    for first, last, cup in CUP_ROUNDS.get(league, []):
        if overlaps((first, last)):
            return cup
    return t("no_games")

@st.cache_data(show_spinner=False)
def load_matchday_dates(league, data_version):
    # {matchday: its middle date} this season, from the saved results. The
    # middle date, not the first, so one game brought forward doesn't move it.
    try:
        season_start = load_dataset_processing().SEASON_START_DATES[league].tz_convert(None)
        files = [f for f in os.listdir("data") if f.startswith(f"past_{league}_") and f.endswith(".csv")]
        df = pd.concat([pd.read_csv(f"data/{f}", usecols=["utcDate", "matchday"]) for f in files])
    except Exception:
        return {}
    df["day"] = pd.to_datetime(df["utcDate"], utc=True, errors="coerce").dt.tz_convert(None).dt.normalize()
    df = df[(df["day"] >= season_start) & df["matchday"].notna()]
    return {int(md): g["day"].sort_values().iloc[len(g) // 2] for md, g in df.groupby("matchday")}

def week_changes(history, days=7):
    """(change in percentage points per (team, metric) since the last run at
    least `days` days before the latest one, that run's date, whether these
    are a finished season's final days), or (None, None, False).

    Once a season is over every chance sits at 0% or 100% and nothing moves
    any more, so the week is measured up to the day the final outcome was
    reached instead: the season's final week stays on the page."""
    if history.empty:
        return None, None, False
    latest = history["day"].max()
    final = False
    last = history[history["day"] == latest].set_index(["team", "metric"])["pct"]
    if last.isin([0, 100]).all():
        settled = latest
        for day in sorted(history["day"].unique(), reverse=True)[1:]:
            if not history[history["day"] == day].set_index(["team", "metric"])["pct"].reindex(last.index).equals(last):
                break
            settled = day
        if latest - settled >= pd.Timedelta(days=days):
            latest, final = settled, True
    earlier = history.loc[history["day"] <= latest - pd.Timedelta(days=days), "day"]
    if earlier.empty:
        return None, None, False
    base_day = earlier.max()
    now = history[history["day"] == latest].set_index(["team", "metric"])["pct"]
    then = history[history["day"] == base_day].set_index(["team", "metric"])["pct"]
    return (now - then).dropna(), base_day, final

def metric_label(league, metric):
    # "Title", "Top 4", "Promotion", "Relegation"... for one tracked metric
    zones = LEAGUE_ZONES[league]
    if metric == "top":
        return t(f"m_top_{zones['top_kind']}", n=zones["top"][1])
    if metric == "playoff":
        return t("m_playoff", n=zones["top_playoff"][1])
    return t(f"m_{metric}")

def short_date(day, lang):
    return f"{day.day} {SHORT_MONTHS[lang][day.month - 1]}"

# ------------------------------- 
# 5️⃣ PAGE STYLING + SELECTBOX + CONTACT PANEL

# The CSS below referenced "Inter" as a font-family all along, but nothing ever loaded
# it -- so every element silently fell back to Roboto/Arial. This actually loads it.
st.markdown("""
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
""", unsafe_allow_html=True)

st.markdown("""
<style>
/* ================================
   DESIGN TOKENS
   Light by default (grey page, white cards), whatever the visitor's device is
   set to. The dark switch redefines these variables (DARK_TOKENS, below), and
   everything else reads them.
================================ */
:root {
    --page-bg: #f2f2f2;
    --card-bg: #ffffff;
    --text-main: #222222;
    --card-shadow: 0 2px 10px rgba(0,0,0,0.06);
    --card-shadow-hover: 0 6px 18px rgba(0,0,0,0.10);
    --border-light: #e3e3e3;
    --accent-text: #2E7D32;
    --section-band-bg: #eaf5ec;
    --good-text: #2E7D32;
    --bad-text: #C62828;
    --good-bg: rgba(46,125,50,0.10);
    --bad-bg: rgba(198,40,40,0.08);
    --hero-top: #e3f1e5;
    --hero-ink: #16301a;
    --hero-line: rgba(46,125,50,0.28);
}

/* One consistent typeface everywhere -- native Streamlit widgets included, not
   just the custom HTML sections -- so nothing looks like it belongs to a
   different page. */
.stApp, .stApp * {
    font-family: 'Inter', Roboto, Arial, sans-serif !important;
}

html {
    /* both-edges (not just stable) reserves matching gutter space on the left
       too, even though nothing ever scrolls there -- with only the right edge
       reserved, that space came out of the usable width asymmetrically, which
       is what was still pulling every calc(-50vw + 50%) full-bleed section
       (hero, methodology band, about band) a few pixels left of true center
       even after switching from "no reservation at all" to this. */
    scrollbar-gutter: stable both-edges;
}
body, .main, .stApp {
    background-color: var(--page-bg) !important;
    color: var(--text-main);
}
h1, h2, h3, .stMarkdown p, .stSelectbox label { text-align: center !important; }

/* Streamlit auto-adds an anchor-link icon to every heading (h1/h2/h3) for
   in-page linking. It's invisible until hover, but still reserves layout
   space next to the text -- which is exactly why headings specifically
   looked slightly left-of-center while plain paragraphs (no anchor icon)
   centered correctly. Removing it entirely also frees the space it reserved. */
[data-testid="stHeaderActionElements"] {
    display: none !important;
}
h1 a[href^="#"], h2 a[href^="#"], h3 a[href^="#"] {
    display: none !important;
}

/* Shared white "page section" card -- hero, methodology and about-me all use
   this for a consistent surface, radius and shadow. Each section keeps its own
   inline padding/max-width/margin so widths can still differ on purpose. */
.app-card {
    background-color: var(--card-bg);
    color: var(--text-main);
    border-radius: 8px;
    box-shadow: var(--card-shadow);
    transition: box-shadow 0.2s ease, transform 0.2s ease;
}
.app-card:hover { box-shadow: var(--card-shadow-hover); }
.app-card a, .app-card h1, .app-card h3 { color: var(--accent-text); }
.app-card h3 { font-size: 22px; font-weight: 700; }
/* A slim brand-green rule along the top edge of every card below the hero
   banner -- a small, repeated visual anchor tying the rest of the page
   back to the banner's colour without repeating its full treatment. */
.app-card { border-top: 4px solid #2E7D32; }

/* Hero: a short, centred intro on a light green band that fades into the page. Colours come from the theme
   tokens, so it follows light and dark mode like the rest of the page.
   Full-bleed via margin calc(-50vw + 50%) (100vw would overshoot by the
   scrollbar gutter reserved further up); margin-top cancels
   .block-container's 2rem top padding. */
.hero-banner {
    margin-left: calc(-50vw + 50%);
    margin-right: calc(-50vw + 50%);
    margin-top: -2rem;
    margin-bottom: 24px;
    padding: 30px 24px 26px;
    background:
        linear-gradient(180deg, var(--hero-top) 0%, var(--page-bg) 100%);
}
.hero-inner { max-width: 760px; margin: 0 auto; text-align: center; }
.hero-banner .hero-copy h1 {
    color: var(--hero-ink) !important;
    font-size: clamp(30px, 3.2vw, 42px);
    font-weight: 800;
    line-height: 1.02;
    letter-spacing: -0.03em;
    margin: 0 0 10px;
    padding: 0 !important;
    text-align: center !important;
    text-wrap: balance;
}
.hero-banner .hero-copy .hero-lead, .hero-banner .hero-copy .hero-description { text-wrap: balance; }
.hero-banner .hero-copy .hero-lead {
    color: var(--accent-text);
    font-size: clamp(16px, 1.4vw, 19px);
    font-weight: 700;
    line-height: 1.3;
    margin: 0 0 6px;
    text-align: center !important;
}
.hero-banner .hero-copy .hero-description {
    color: var(--text-main);
    opacity: 0.8;
    font-size: 15px;
    line-height: 1.55;
    max-width: 560px;
    margin: 0 auto 12px;
    text-align: center !important;
}
.hero-banner .hero-copy .hero-meta {
    color: var(--text-main);
    font-size: 13px;
    margin: 0;
    text-align: center !important;
}
.hero-meta a {
    color: var(--accent-text) !important;
    font-weight: 600;
    text-decoration: none !important;
}
.hero-meta a:hover { text-decoration: underline !important; text-underline-offset: 3px; }

/* Between phone and desktop, the title would run into the language pills in
   the top-right corner: start it below them */
@media (min-width: 601px) and (max-width: 1320px) {
    .hero-banner { padding-top: 56px; }
}
@media (max-width: 600px) {
    /* Extra top padding clears the language pills, which sit over the top
       of this banner on phones */
    .hero-banner { padding: 52px 16px 20px; }
}
.app-card p, .app-card li { color: var(--text-main); font-size: 15px; line-height: 1.6; }


/* Full-bleed methodology band -- same edge-to-edge technique as .hero-banner,
   but a light green tint instead of solid brand green: this section needs to
   read as a distinct "zone" of the page (band / white table card / band)
   without competing with the hero for visual weight. */
.methodology-band {
    margin-left: calc(-50vw + 50%);
    margin-right: calc(-50vw + 50%);
    margin-top: 18px;
    margin-bottom: 18px;
    padding: 40px 24px 48px;
    background-color: var(--section-band-bg);
    border-top: 1px solid rgba(46,125,50,0.25);
    border-bottom: 1px solid rgba(46,125,50,0.25);
    text-align: center;
}
/* 1280px rather than the original 980px -- at 980 the 4-per-row step cards
   were narrow enough that longer steps (Team Strengths) ran far taller than
   the rest. The intro paragraph keeps its own 640px cap for readability. */
.methodology-inner { max-width: 1280px; margin: 0 auto; }
/* Shared type scale for every section title on the page -- hero h1 is the one
   deliberately bigger headline, everything below it (methodology, the league
   results table, about-me) reads as the same "section title" weight/size so
   the page has one consistent two-tier heading hierarchy instead of every
   section inventing its own. Each band only supplies the colour that reads
   against its own background. */
.methodology-heading, .about-heading, .results-heading { margin: 0 0 10px; font-size: 26px; font-weight: 800; }
/* Streamlit's own h2 size outranks the class above inside markdown blocks */
[data-testid="stMarkdownContainer"] h2.results-heading { font-size: 30px !important; padding: 0 !important; margin: 0 0 4px !important; letter-spacing: -0.01em; }
/* Every other section title on one size: the method, about me, and the season chart */
[data-testid="stMarkdownContainer"] .methodology-heading,
[data-testid="stMarkdownContainer"] .about-heading,
.trend-head .trend-title { font-size: 26px !important; font-weight: 800; padding: 0 !important; letter-spacing: -0.01em; }
/* Links in the method and about sections in the site's green, like every other link */
.methodology-band a, .about-band a { color: var(--accent-text) !important; text-underline-offset: 2px; }
/* The contact chips are always white, so their icons keep the light page's green */
.about-band a.icon-chip { color: #2E7D32 !important; }
/* Scoped with the band ancestor (not just the bare class) on purpose --
   Streamlit injects its own ".st-emotion-cache-XXXX h1,h2,h3 { color:
   inherit }" rule per container, which is class+type (0,1,1) and silently
   outranks a bare ".methodology-heading"/".about-heading" class (0,1,0),
   even though it comes first in source order. One extra ancestor class
   brings ours to (0,2,0), which wins for real instead of by lucky
   coincidence (methodology's "inherit" happened to resolve to the same
   colour anyway; about's did not -- it inherited dark body text onto a
   green background). */
.methodology-band .methodology-heading { color: var(--text-main); }
.methodology-intro-text {
    /* !important on margin too, not just text-align -- Streamlit's own
       markdown-container rule for <p> sets margin with higher specificity
       than this bare class, collapsing "0 auto" down to "0 0" and pinning
       the box flush-left in its parent instead of centering it (each line's
       text still rendered centered *within* that mispositioned box, which is
       what made it look like a narrower, off-center paragraph rather than an
       obviously blank margin bug). */
    max-width: 640px; margin: 0 auto !important; color: var(--text-main);
    font-size: 15px; line-height: 1.6;
    text-align: center !important;
}
/* The method as a row of steps joined by a line. Each step shows its number
   and name; its details open in a small box on hover, or on tap (focus) on
   touch screens. 4 + 4 on medium screens, a plain list on phones. */
.method-flow {
    display: grid;
    grid-template-columns: repeat(8, 1fr);
    max-width: 880px;
    margin: 32px auto 8px;
}
.flow-step { position: relative; padding: 0 6px; text-align: center; cursor: default; outline: none; }
.flow-step::before {
    /* From the edge of the previous circle to the edge of this one, so the
       line never runs through a circle */
    content: ""; position: absolute; top: 17px; left: calc(-50% + 24px); width: calc(100% - 48px); height: 2px;
    background-color: var(--accent-text); opacity: 0.3;
}
.flow-step:first-child::before { display: none; }
.flow-num {
    position: relative; display: inline-flex; align-items: center; justify-content: center;
    width: 36px; height: 36px; border-radius: 50%;
    background-color: var(--section-band-bg); border: 2px solid var(--accent-text);
    color: var(--accent-text); font-weight: 800; font-size: 15px;
    transition: background-color 0.15s ease, color 0.15s ease;
}
.flow-step:hover .flow-num, .flow-step:focus .flow-num { background-color: var(--accent-text); color: #fff; }
/* One word per line ("Betting / odds"), so the row stays compact */
.flow-title { display: block; width: min-content; margin: 10px auto 0; font-size: 14px; font-weight: 700; line-height: 1.3; color: var(--text-main); }
.flow-tip {
    position: absolute; top: 100%; left: 50%; transform: translateX(-50%); z-index: 5;
    width: 250px; margin-top: 10px; padding: 12px 14px;
    background-color: var(--card-bg); border: 1px solid var(--border-light); border-radius: 8px;
    box-shadow: var(--card-shadow); color: var(--text-main);
    font-size: 13px; line-height: 1.5; text-align: left;
    opacity: 0; visibility: hidden; transition: opacity 0.15s ease;
}
/* The details read as a sentence in the box */
.flow-tip::first-letter { text-transform: uppercase; }
/* Invisible bridge over the gap, so the box stays open on the way to its links */
.flow-tip::before { content: ""; position: absolute; top: -12px; left: 0; right: 0; height: 12px; }
.flow-step:hover .flow-tip, .flow-step:focus .flow-tip, .flow-step:focus-within .flow-tip { opacity: 1; visibility: visible; }
.flow-step:first-child .flow-tip { left: 0; transform: none; }
.flow-step:last-child .flow-tip { left: auto; right: 0; transform: none; }
@media (max-width: 1000px) {
    .method-flow { grid-template-columns: repeat(4, 1fr); row-gap: 28px; }
    .flow-step:nth-child(5)::before { display: none; }
    .flow-step:nth-child(4) .flow-tip, .flow-step:nth-child(8) .flow-tip { left: auto; right: 0; transform: none; }
    .flow-step:nth-child(5) .flow-tip { left: 0; transform: none; }
}
@media (max-width: 600px) {
    .method-flow { grid-template-columns: 1fr; row-gap: 14px; }
    .flow-step { display: grid; grid-template-columns: 36px 1fr; column-gap: 12px; text-align: left; }
    .flow-step::before { display: none; }
    .flow-title { width: auto; margin: 7px 0 0; }
    .flow-tip {
        position: static; grid-column: 2; width: auto; transform: none; margin: 2px 0 0; padding: 0;
        background: none; border: 0; box-shadow: none; opacity: 1; visibility: visible;
    }
    .flow-tip::before { display: none; }
}

/* Full-bleed "About Me" closing band -- same edge-to-edge technique as the
   hero, but the methodology band's light tint rather than a solid brand-green
   gradient, so the page closes on the same quiet register the methodology
   band opened with instead of bookending with two bold green sections. */
.about-band {
    margin-left: calc(-50vw + 50%);
    margin-right: calc(-50vw + 50%);
    margin-top: 18px;
    margin-bottom: 0;
    padding: 48px 24px 44px;
    background-color: var(--section-band-bg);
    border-top: 1px solid rgba(46,125,50,0.25);
    border-bottom: 1px solid rgba(46,125,50,0.25);
    text-align: center;
}
.about-band-inner { max-width: 680px; margin: 0 auto; }
.about-band .about-heading { color: var(--text-main); }
/* Room between these two section titles and the text under them */
.about-band .about-heading, .methodology-band .methodology-heading { margin-bottom: 18px !important; }
.about-band p { color: var(--text-main); font-size: 16px; line-height: 1.6; margin: 0 0 12px; }
.about-band .about-cta-text {
    margin: 8px 0 0; font-size: 17px; font-weight: 700; color: var(--accent-text);
}
.about-band .icon-row { margin-top: 20px; }

/* Small white chip behind each contact icon in the About Me footer. The icons
   are inline SVGs (sharp on any screen) drawn in the chip's dark colour, so
   they need the guaranteed-light backdrop in any theme. */
.icon-chip {
    display: inline-flex; align-items: center; justify-content: center;
    width: 40px; height: 40px; margin: 0 8px;
    background: #ffffff; border-radius: 50%; color: #1f1f1f;
    box-shadow: 0 1px 3px rgba(0,0,0,0.15);
    text-decoration: none; transition: transform 0.2s ease;
}
.icon-chip:hover { transform: scale(1.08); }

/* "Last updated" status pill (replaces the old full-width st.info()-style
   box): a small centred chip with a live dot, the relative time in bold and
   the exact run time muted after it. */
.status-wrap { display: flex; justify-content: center; margin: 14px 0 28px; }
.status-banner {
    display: inline-flex; align-items: center; flex-wrap: wrap; justify-content: center; gap: 4px 8px;
    padding: 7px 16px; border-radius: 999px;
    background-color: var(--card-bg); border: 1px solid var(--border-light); box-shadow: var(--card-shadow);
    color: var(--text-main); font-size: 13px; text-align: center;
}
.status-banner b { font-weight: 600; }
.status-sep, .status-date { opacity: 0.6; font-variant-numeric: tabular-nums; }
.status-dot {
    width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0;
    background-color: #2E7D32;
}
.status-banner.stale .status-dot { background-color: #F0A04B; }
/* Phones: the pill doesn't fit on one line, and wrapping left the "·" dangling
   at the end of the first line -- stack it as two centred lines instead. */
@media (max-width: 600px) {
    .status-banner { flex-direction: column; gap: 2px; border-radius: 16px; padding: 8px 18px; }
    .status-banner b { display: inline-flex; align-items: center; gap: 8px; }
    .status-banner > .status-dot { display: none; }
    .status-banner b::before {
        content: ""; width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0;
        background-color: #2E7D32;
    }
    .status-banner.stale b::before { background-color: #F0A04B; }
    .status-sep { display: none; }
}

/* Data table: deliberately a fixed light card in any theme, same reasoning as
   the icon chips -- the pandas-rendered cells inside are colour-graded assuming
   a light background, so the frame around them stays light too. */
.table-card {
    background-color: #ffffff;
    border-radius: 8px;
    box-shadow: 0 2px 10px rgba(0,0,0,0.06);
    padding: 20px 24px;
    width: 100%;
    margin: 30px auto 18px;
}
div.table-wrapper { width: 100%; overflow-x: auto; }

/* Streamlit 1.66 draws a grey keyboard-focus frame around the whole scrolling
   page (an inset box-shadow on a sticky stMain::before) as soon as you click
   and then scroll with the arrow keys or space -- it stays put while the
   content scrolls past, so it reads as stray lines across the page. */
[data-testid="stMain"]::before { box-shadow: none !important; }
/* The full-bleed bands (hero, methodology, about) size themselves with 100vw,
   which counts the scrollbar's width too, so the page came out a few px wider
   than the screen and grew a sideways scrollbar. Nothing on the page should
   scroll sideways except the table, which has its own scroll box. */
[data-testid="stMain"] { overflow-x: hidden; }

/* "Matchday 9 of 38 · 29 to play" under the league name */
.season-progress { margin: -4px 0 0; font-size: 14px; font-weight: 500; color: var(--text-main); opacity: 0.7; }

/* Instant hover explanation on each percentage cell (see add_cell_tooltips).
   z-index clears the sticky frozen columns (z-index up to 6). */
/* Team cells are sticky (frozen column), which already anchors the tip --
   position:relative here would un-freeze them. */
td.has-tip:not(.team-tip) { position: relative; }
.cell-tip {
    display: none; position: absolute; bottom: calc(100% + 6px); left: 0; z-index: 20;
    padding: 6px 10px; border-radius: 6px; background-color: #1f2a22; color: #ffffff;
    font-size: 12px !important; font-weight: 500; text-align: left; white-space: nowrap;
    box-shadow: 0 4px 12px rgba(0,0,0,0.2); pointer-events: none;
}
td.has-tip:hover .cell-tip { display: block; }
td.tip-below .cell-tip { bottom: auto; top: calc(100% + 6px); }
td.tip-left .cell-tip { left: auto; right: 0; }
/* Team-name hover: last five results with W/D/L chips */
/* Lift the hovered team cell above the other frozen cells (z-index up to 6),
   which otherwise paint over its tip row by row. */
td.team-tip:hover { z-index: 10; text-decoration: underline dotted; text-underline-offset: 3px; }
td.team-tip .cell-tip { padding: 8px 12px; text-decoration: none; }
.form-title { display: block; margin-bottom: 5px; font-size: 12px; font-weight: 700; opacity: 0.8; }
.form-title.later { margin-top: 9px; }
.form-game { display: flex; align-items: center; gap: 8px; padding: 2px 6px; margin: 0 -6px; border-radius: 4px; font-weight: 500; }
.form-game.latest { background-color: rgba(255,255,255,0.12); }
.form-date { min-width: 44px; opacity: 0.65; font-variant-numeric: tabular-nums; }
.form-chip {
    display: inline-flex; align-items: center; justify-content: center; width: 20px; height: 20px;
    border-radius: 4px; font-size: 12px; font-weight: 700; color: #ffffff;
}
.form-chip.W { background-color: #2E7D32; }
.form-chip.D { background-color: #8A8F8B; }
.form-chip.L { background-color: #D84343; }
.form-score { min-width: 30px; font-weight: 700; font-variant-numeric: tabular-nums; }

/* Zone legend under the table -- fixed light colours, since it sits inside
   the always-white table card. */
.zone-legend { display: flex; flex-wrap: wrap; gap: 6px 16px; margin-top: 12px; font-size: 12px; color: #555; }
.zone-legend .swatch { display: inline-block; width: 10px; height: 10px; border-radius: 2px; margin-right: 6px; vertical-align: -1px; }
.zone-legend .zone-note { font-style: italic; opacity: 0.8; }
.zone-legend .table-note { margin-left: auto; opacity: 0.8; }
@media (max-width: 860px) { .zone-legend .table-note { margin-left: 0; flex-basis: 100%; } }

/* Headline cards above the table: title race, race for the top places,
   relegation. Same card look as the methodology steps; three across on
   desktop, stacking to one column on phones. */
.headline-cards {
    display: grid;
    /* Explicit counts rather than auto-fit, which left a lone card on its own
       row (3 + 1, 2 + 1): three cards stay in one row, four (Championship) go
       4 across, then 2 x 2; everything stacks on narrow screens. */
    grid-template-columns: repeat(3, 1fr);
    gap: 18px;
    margin: 26px 0 6px;
}
.headline-cards.four { grid-template-columns: repeat(4, 1fr); }
.headline-cards.five { grid-template-columns: repeat(5, 1fr); }
/* Five cards (the Championship): below 1280px, two per row with the last one
   spanning the full row, so no card is left alone */
@media (max-width: 1279px) {
    .headline-cards.five { grid-template-columns: repeat(2, 1fr); }
    .headline-cards.five > .headline-card:last-child { grid-column: 1 / -1; }
}
@media (max-width: 1279px) { .headline-cards.four { grid-template-columns: repeat(2, 1fr); } }
@media (max-width: 860px) { .headline-cards { grid-template-columns: 1fr; } }
@media (max-width: 600px) { .headline-cards.four, .headline-cards.five { grid-template-columns: 1fr; } }
.headline-card {
    background-color: var(--card-bg);
    border-radius: 8px;
    box-shadow: var(--card-shadow);
    border-top: 3px solid #2E7D32;
    padding: 20px 22px 14px;
    text-align: left;
}
.headline-card.relegation { border-top-color: #D84343; }
.headline-title { font-size: 15px; font-weight: 700; color: var(--text-main); }
.headline-sub { margin: 3px 0 16px; font-size: 13px; line-height: 1.4; color: var(--text-main); opacity: 0.7; }
.headline-row {
    display: grid; grid-template-columns: 1fr auto; gap: 3px 10px; align-items: baseline;
    margin-bottom: 12px; font-size: 14px; color: var(--text-main);
}
/* Long club names wrap onto a second line rather than being cut off */
.headline-row .team { font-weight: 600; line-height: 1.3; overflow-wrap: anywhere; }
.headline-row .pct { font-weight: 700; font-variant-numeric: tabular-nums; white-space: nowrap; }
.headline-bar { grid-column: 1 / -1; height: 4px; border-radius: 2px; background-color: var(--border-light); overflow: hidden; }
.headline-bar span { display: block; height: 100%; background-color: #2E7D32; }
.headline-card.relegation .headline-bar span { background-color: #D84343; }
/* Cards expand on click to a longer list (hidden checkbox + full-card
   label). Every card stretches to the tallest in its row, with the toggle
   pushed to the bottom, so collapsed cards always line up. */
.headline-card { display: flex; flex-direction: column; cursor: pointer; transition: box-shadow 0.2s ease; }
.headline-card:hover { box-shadow: var(--card-shadow-hover); }
.headline-check { display: none; }
.headline-label { display: flex; flex-direction: column; flex: 1; cursor: pointer; margin: 0; }
div.headline-label { cursor: default; }
.headline-long, .headline-check:checked + .headline-label .headline-short { display: none; }
.headline-check:checked + .headline-label .headline-long { display: block; }
.headline-toggle { display: block; margin: auto 0 4px; padding-top: 2px; font-size: 13px; font-weight: 600; color: var(--accent-text); }
.headline-toggle .less, .headline-check:checked + .headline-label .headline-toggle .more { display: none; }
.headline-check:checked + .headline-label .headline-toggle .less { display: inline; }
.mover-row {
    display: grid; grid-template-columns: minmax(0, 1fr) 4.2em; gap: 0 8px; align-items: baseline;
    margin-bottom: 6px; font-size: 14px; color: var(--text-main);
}
/* Mover rows have a second line instead of a bar, so they're spaced tighter
   to fit four in the same height as the other cards' four rows */
.mover-row .team { font-weight: 600; line-height: 1.3; overflow-wrap: anywhere; }
.mover-row .mv-delta { font-weight: 700; font-variant-numeric: tabular-nums; white-space: nowrap; text-align: right; }
.mover-row .mv-delta.good { color: var(--good-text); }
.mover-row .mv-delta.bad { color: var(--bad-text); }
.mover-row .mv-what { grid-column: 1 / -1; font-size: 12px; line-height: 1.25; opacity: 0.65;
    font-variant-numeric: tabular-nums; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.headline-card.movers { border-top-color: #8A8F8B; }
.headline-cutoff {
    margin: -2px 0 9px; padding-top: 4px; border-top: 1px dashed var(--accent-text);
    font-size: 12px; font-weight: 600; color: var(--accent-text); text-align: right;
}
/* Change over the last 7 days, before each card percentage */
.headline-row .delta { margin-right: 7px; font-size: 12px; font-weight: 700; }
.delta.good { color: var(--good-text); }
.delta.bad { color: var(--bad-text); }
.delta-note { margin: 8px 2px 0; font-size: 12px; color: var(--text-main); opacity: 0.65; text-align: right; }

/* Season trend: a white card around Streamlit's own radio, multiselect and chart */
.st-key-trend_card {
    background-color: var(--card-bg);
    border-radius: 8px;
    box-shadow: var(--card-shadow);
    border-top: 3px solid #2E7D32;
    padding: 22px 24px 12px;
    margin-top: 22px;
}
.trend-head { text-align: center; }
.trend-head .trend-title { margin: 0; padding: 0; color: var(--text-main); }
.st-key-trend_card .trend-head p.trend-sub { margin: 4px 0 0; font-size: 14px; color: var(--text-main); opacity: 0.7; }
.st-key-trend_card [data-testid="stElementContainer"]:has(.stRadio) { width: 100% !important; }
.st-key-trend_card .stRadio { display: flex; justify-content: center; width: 100%; }
.st-key-trend_card [role="radiogroup"] { justify-content: center; gap: 6px 22px; }
.st-key-trend_card iframe { margin-top: 12px; }
/* Let the team picker grow to fit its tags instead of scrolling inside itself */
.st-key-trend_card [data-testid="stMultiSelect"] div { max-height: none !important; }
/* Streamlit's own widgets stay in its light theme, so in dark mode the chart
   card's radio and team picker take the page's colours instead. */
.st-key-trend_card .stRadio label p,
.st-key-trend_card [data-testid="stWidgetLabel"] p { color: var(--text-main) !important; }
.st-key-trend_card [data-baseweb="select"] > div,
.st-key-trend_card [data-testid="stMultiSelect"] [role="group"] { background-color: var(--card-bg) !important; border-color: var(--border-light) !important; }
.st-key-trend_card [data-baseweb="select"] input,
.st-key-trend_card [data-baseweb="select"] svg,
.st-key-trend_card [data-testid="stMultiSelect"] [role="group"] input,
.st-key-trend_card [data-testid="stMultiSelect"] [role="group"] svg { color: var(--text-main) !important; }
[data-baseweb="popover"] ul, [role="listbox"] { background-color: var(--card-bg) !important; }
[data-baseweb="popover"] li, [role="listbox"] [role="option"] { color: var(--text-main) !important; }
.st-key-trend_card [data-testid="stMultiSelect"] div:has(> span > span) { overflow-y: visible !important; height: auto !important; }
@media (max-width: 600px) { .st-key-trend_card { padding: 18px 12px 8px; } }

/* Desktop: freeze the first five columns (POS, TEAM, GP, GD, PTS) while
   scrolling horizontally through the position-percentage columns -- same
   sticky technique as the mobile block below, just extended from two
   columns to four since desktop has the width to spare and a 20-column
   table otherwise loses the team/points context off-screen to the left.
   Fixed (not min-) widths on the frozen columns are required here, not
   just cosmetic -- each one's sticky "left" offset is the running total of
   the widths before it, so if a column were allowed to grow past its
   assumed width the next one's offset would be wrong and they'd overlap. */
@media (min-width: 601px) {
    /* table-layout:fixed is what makes the explicit widths below (and so the
       sticky "left" offsets, which are a running total of them) reliable --
       under the default "auto" layout the browser sizes columns from their
       content instead and silently shrinks a specified width below what's
       asked for (measured: a 170px TEAM column collapsed to 83px for a short
       name like "Espanyol"), which desyncs every offset after it and makes
       the frozen columns overlap the scrolling ones. */
    table { width: 100%; border-collapse: collapse; table-layout: fixed; }
    th, td { overflow: visible !important; white-space: normal !important; text-align: center !important; font-size: 14px !important; padding: 6px 6px !important; }

    /* Every column except TEAM must never wrap -- a wrapped cell makes its
       whole row taller, which looks broken for a results table. Widths below
       are sized from the actual rendered font (measured against the live
       page, 14px/600 for headers, 14px/500 for data): "100.00%" -- the
       longest a percentage cell can ever be -- needs ~71px including the
       6px+6px cell padding, so 78px leaves real headroom rather than being
       exactly on the edge like the previous 60px (which is why cells were
       wrapping to "12.26" / "%" on two lines). Same story for "POS": the
       header text alone needs ~41px, more than the previous 40px column. */
    th:nth-child(n+6), td:nth-child(n+6) { width: 78px; white-space: nowrap !important; }

    /* left offsets below are each 1px less than the exact running-total
       width (46, 258, 300, 346): at rest this changes nothing, since a sticky
       element's resting position comes from normal table layout, not from
       "left" (that only kicks in once actively stuck). While scrolled,
       though, Chromium occasionally rounds two adjacent stuck sticky cells
       to different device pixels and leaves a hairline gap between them
       that shows the scrolling content behind it through the seam. A
       deliberate 1px overlap, safely covered by the earlier column's
       higher z-index, absorbs that rounding error instead of exposing it. */
    th:nth-child(1), td:nth-child(1) {
        width: 46px; white-space: nowrap !important;
        position: sticky; left: 0; z-index: 5; background-color: inherit;
    }
    /* TEAM never wraps either: 212px fits the longest name in any of the 9
       leagues on one line ("Borussia Mönchengladbach", 188px in Inter
       600/14px, "Wolverhampton Wanderers" 186px) plus the 6px+6px padding,
       with a few px to spare. At the old 170px both wrapped onto two lines. */
    th:nth-child(2), td:nth-child(2) {
        width: 212px; text-align: left !important; white-space: nowrap !important;
        position: sticky; left: 46px; z-index: 4; background-color: inherit;
    }
    th:nth-child(3), td:nth-child(3) {
        width: 42px; white-space: nowrap !important;
        position: sticky; left: 258px; z-index: 3; background-color: inherit;
    }
    /* GD: "−100" is the widest it ever needs, same width as PTS */
    th:nth-child(4), td:nth-child(4) {
        width: 46px; white-space: nowrap !important;
        position: sticky; left: 300px; z-index: 2; background-color: inherit;
    }
    th:nth-child(5), td:nth-child(5) {
        width: 46px; white-space: nowrap !important;
        position: sticky; left: 346px; z-index: 1; background-color: inherit;
    }
    /* Brazil freezes a sixth column: wins (W) before goal difference, as the
       Brasileirão's first tiebreak. Same running-total offsets, one column on. */
    .six-lead th:nth-child(1), .six-lead td:nth-child(1) { z-index: 6; }
    .six-lead th:nth-child(2), .six-lead td:nth-child(2) { z-index: 5; }
    .six-lead th:nth-child(3), .six-lead td:nth-child(3) { z-index: 4; }
    .six-lead th:nth-child(4), .six-lead td:nth-child(4) { width: 42px; left: 300px; z-index: 3; }
    .six-lead th:nth-child(5), .six-lead td:nth-child(5) { left: 342px; z-index: 2; }
    .six-lead th:nth-child(6), .six-lead td:nth-child(6) {
        width: 46px; white-space: nowrap !important;
        position: sticky; left: 388px; z-index: 1; background-color: inherit;
    }    /* Keep the hovered team cell's tip above the other frozen cells */
    .six-lead td.team-tip:hover { z-index: 10; }
}

/* Mobile: fix first two columns when scrolling horizontally */
@media (max-width: 600px) {
    table { width: 100%; border-collapse: collapse; }
    /* Smaller text and padding than on desktop, so a phone shows points and
       the first percentages next to the team without scrolling sideways */
    th, td { white-space: nowrap !important; font-size: 12px !important; padding: 5px 5px !important; }
    .table-card { padding: 12px 8px; }
    /* Narrower page margins on phones: more room for the table and cards */
    .block-container { padding-left: 10px !important; padding-right: 10px !important; }

    /* Sticky first column: POS, a fixed 34px so the TEAM column's offset holds */
    th:nth-child(1), td:nth-child(1) {
        width: 34px; min-width: 34px; max-width: 34px;
        position: sticky;
        left: 0;
        z-index: 3;
        background-color: inherit;
    }

    /* Sticky second column: TEAM. 1px less than the POS column's width on
       purpose -- see the desktop block's comment above for why. */
    th:nth-child(2), td:nth-child(2) {
        position: sticky;
        left: 33px;
        z-index: 2;
        background-color: inherit;
        text-align: left !important;
    }
}

/* ================================
   LEAGUE PILL BUTTONS (built from plain st.button, not st.segmented_control)
   segmented_control's internal styling proved too hard to reliably override --
   two attempts at its selected-state color and width both lost to Streamlit's
   own internal CSS. st.button renders correctly in this exact environment,
   so the pill row is built from st.button + st.columns instead: full page width and even spacing come for
   free from st.columns (real layout, not a style override), and un/selected
   look comes from Streamlit's own long-established primary/secondary button
   "kind" attribute rather than a newer widget's internals.
================================ */
div.stButton > button[kind="secondary"] {
    background-color: var(--card-bg) !important;
    color: var(--text-main) !important;
    border: 1px solid var(--border-light) !important;
    box-shadow: 0 1px 4px rgba(0,0,0,0.05);
    font-weight: 500 !important;
}
div.stButton > button[kind="secondary"]:hover {
    background-color: var(--section-band-bg) !important;
    color: var(--text-main) !important;
    border-color: #a5d6a7 !important;
}
/* Selected league pill */
div.stButton > button[kind="primary"] {
    background-color: #2E7D32 !important;
    color: #ffffff !important;
    border: none !important;
    font-weight: 600 !important;
}
div.stButton > button[kind="primary"]:hover {
    background-color: #245f27 !important;
    color: #ffffff !important;
}
/* Every pill label is "League name\n\nCODE" so they're all the same shape
   regardless of how long the league name is (previously sized by whatever
   text happened to wrap to, so some pills looked bigger than others).
   Streamlit renders the \n\n as a real markdown paragraph break (confirmed --
   the two-line layout itself works), but that means each line is its own <p>
   with the browser's default paragraph margin, which showed up as a visible
   blank line between them. Zeroing that margin keeps the two lines but
   removes the gap; white-space:pre-line is a safety net for any Streamlit
   version that renders the label as plain text instead. */
div.stButton > button {
    /* Fixed (not just minimum) height, tall enough for a name that wraps to
       two lines (e.g. "Premier League" once Primeira Liga's addition
       narrowed each column) -- otherwise that one pill grows past the
       others' natural single-line height instead of them matching it.
       Flex-centering keeps shorter single-line labels looking centered in
       the taller box rather than stuck at the top. */
    height: 60px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    white-space: pre-line;
    line-height: 1.3;
    text-align: center;
}
div.stButton > button p {
    margin: 0 !important;
}
/* Newer Streamlit (seen on 1.66; 1.61 was fine) forces button labels onto a
   single truncated line -- nowrap + ellipsis on the markdown container and
   display:inline on its <p>s -- which squashed "Premier League\n\nENG" into
   "Premier League ...". Undo that so the two-line pill layout above holds. */
div.stButton > button [data-testid="stMarkdownContainer"] {
    white-space: normal !important;
    overflow: visible !important;
    text-overflow: clip !important;
}
div.stButton > button [data-testid="stMarkdownContainer"] p {
    display: block !important;
}
div.stButton > button p {
    font-size: 14px;
}
div.stButton > button p:last-child {
    margin-top: 1px !important;
    font-size: 12px;
    letter-spacing: 0.06em;
    opacity: 0.7;
}
/* The language pills are one-line buttons: keep their own size */
.st-key-lang_switcher div.stButton > button p {
    font-size: inherit !important;
    letter-spacing: normal !important;
    opacity: 1 !important;
    margin: 0 !important;
}

/* Laptop/tablet widths: nine pills in one row leave ~107px each at 1280px,
   less than "Championship" needs, so long names broke mid-word ("Cham pions
   hip"). Below 1440px: slightly smaller text and side padding (keeps one row
   down to 1280px); below 1280px: wrap to two rows of 5 + 4. */
@media (min-width: 601px) and (max-width: 1439px) {
    div[data-testid="stHorizontalBlock"]:has(div.stButton):not(.st-key-lang_switcher *) div.stButton > button {
        padding-left: 4px !important;
        padding-right: 4px !important;
    }
    div[data-testid="stHorizontalBlock"]:has(div.stButton):not(.st-key-lang_switcher *) div.stButton > button p:first-child {
        font-size: 13px !important;
    }
}
@media (min-width: 601px) and (max-width: 1279px) {
    div[data-testid="stHorizontalBlock"]:has(div.stButton):not(.st-key-lang_switcher *) {
        flex-wrap: wrap !important;
        gap: 8px !important;
    }
    div[data-testid="stHorizontalBlock"]:has(div.stButton):not(.st-key-lang_switcher *) > div[data-testid="stColumn"] {
        flex: 0 0 calc((100% - 32px) / 5) !important;
        width: calc((100% - 32px) / 5) !important;
        min-width: unset !important;
    }
}

/* Mobile: st.columns stacks into 8 full-width rows below Streamlit's own
   responsive breakpoint by default -- that's a lot of vertical space for a
   league picker. A horizontally-scrolling row (tried first) has a real
   discoverability problem -- nothing signals there are more options off-
   screen to the right. With every pill now a fixed, uniform size, 8 leagues
   divides evenly into a 2-column grid instead -- every option visible at
   once, no scrolling, no hidden state. */
@media (max-width: 600px) {
    /* :not(.st-key-lang_switcher *) matters here -- without it this also
       matched the language switcher's own row of 4 buttons (it's a
       stHorizontalBlock containing stButtons too), forcing it into the same
       2-column grid and wrapping it to two rows instead of the single
       centered line it's meant to be. */
    div[data-testid="stHorizontalBlock"]:has(div.stButton):not(.st-key-lang_switcher *) {
        flex-wrap: wrap !important;
        gap: 8px !important;
    }
    div[data-testid="stHorizontalBlock"]:has(div.stButton):not(.st-key-lang_switcher *) > div[data-testid="stColumn"] {
        flex: 0 0 calc(50% - 4px) !important;
        width: calc(50% - 4px) !important;
        min-width: unset !important;
    }
    /* Nine leagues in two columns: the last one spans the row instead of sitting alone */
    div[data-testid="stHorizontalBlock"]:has(div.stButton):not(.st-key-lang_switcher *) > div[data-testid="stColumn"]:last-child {
        flex-basis: 100% !important;
        width: 100% !important;
    }
    /* On a 320px phone each half-width pill leaves ~100px for text after
       Streamlit's 12px side padding -- just short of "Championship", which
       then broke mid-word ("Championshi / p"). Tighter padding gives it room. */
    div[data-testid="stHorizontalBlock"]:has(div.stButton):not(.st-key-lang_switcher *) div.stButton > button {
        padding-left: 4px !important;
        padding-right: 4px !important;
    }
}




div.stButton > button {
    border-radius: 8px !important;
    transition: background-color 0.2s ease;
}
/* Hide Streamlit's own chrome (hamburger menu, "Deploy" button, "Made with
   Streamlit" footer) -- a polished page shouldn't visibly announce the
   dev tool it was built with. display:none (not visibility) so nothing keeps
   reserving space.
   Plain tag selectors AND the newer data-testid ones are both included since
   which one actually matches has changed across Streamlit versions. */
#MainMenu { visibility: hidden; }
footer { visibility: hidden; }
header { display: none; }
[data-testid="stHeader"] { display: none !important; }
[data-testid="stToolbar"] { display: none !important; }
[data-testid="stDecoration"] { display: none !important; }
[data-testid="stStatusWidget"] { display: none !important; }

/* Streamlit still pads .block-container to make room for that header even
   once it's hidden -- without this the page keeps a large empty gap up top.
   Same story at the bottom -- Streamlit's own default padding-bottom (160px,
   originally reserved for its floating toolbar) left a big block of dead grey
   space below the footer text that had nothing to do with our own footer's
   own 30px padding. */
.block-container {
    padding-top: 2rem !important;
    padding-bottom: 0 !important;
}

/* Language switcher -- three small pill buttons (same st.button + st.columns
   pattern as the league picker above, just much smaller), pinned top-right
   via st.container(key=...). Styled like the icon-chips just below it --
   small white rounded chips with a soft shadow -- so the two rows read as
   one deliberate top-right cluster instead of a bolted-on form control. */
/* position:fixed correctly pulls the switcher itself out of the page, but
   Streamlit's vertical-block layout still reserves its normal inter-element
   gap around the now-empty slot it used to sit in, adding dead space above
   the hero card. display:contents drops that wrapping slot out of the flex
   layout entirely so no gap gets reserved for it. */
[data-testid="stLayoutWrapper"]:has(.st-key-lang_switcher) {
    display: contents;
}
/* absolute, not fixed: pinned to the window it floated over whatever
   scrolled underneath (league buttons, cards); now it sits in the hero and
   scrolls away with it, like the phone layout already did. */
/* stMain (the scroll container) is position:static, so without this the
   switcher anchored to a wrapper outside it and stayed put while scrolling. */
[data-testid="stMainBlockContainer"] { position: relative; }
.st-key-lang_switcher {
    position: absolute;
    top: 14px;
    /* The page's own side margin (Streamlit's 5rem block padding), so the
       buttons line up with the right edge of the league buttons and cards */
    right: 5rem;
    z-index: 101;
    width: max-content;
}
/* A little extra space sets the light/dark switch apart from the languages */
.st-key-lang_switcher [data-testid="stColumn"]:last-child { margin-left: 8px; }
.st-key-lang_switcher .st-key-theme_btn button { padding: 0 10px !important; }
.st-key-lang_switcher [data-testid="stHorizontalBlock"] {
    gap: 6px !important;
    flex-wrap: nowrap !important;
}
.st-key-lang_switcher [data-testid="stColumn"] {
    width: max-content !important;
    min-width: unset !important;
    flex: 0 0 auto !important;
}
.st-key-lang_switcher div.stButton > button {
    height: 30px !important;
    min-height: 30px !important;
    padding: 0 4px !important;
    font-size: 12px !important;
    font-weight: 700 !important;
    line-height: 1 !important;
    border-radius: 15px !important;
    white-space: nowrap !important;
    transition: transform 0.15s ease, background-color 0.2s ease;
}
/* This switcher is position:fixed, so it stays on screen after the page
   scrolls the green banner out of view too -- it ends up sitting over the
   plain grey page background just as often as over the banner. A
   translucent "glass" treatment (tried first) reads fine on green but goes
   nearly invisible on grey, so both states are solid white instead, the
   same guaranteed-visible-on-anything treatment already used for the
   contact-icon chips below. Active vs inactive is then carried entirely by
   internal contrast (green border + text vs plain grey text), which reads
   the same regardless of what's behind the pill. */
.st-key-lang_switcher div.stButton > button[kind="secondary"] {
    background-color: #ffffff !important;
    color: #555 !important;
    border: 1px solid transparent !important;
    box-shadow: 0 1px 3px rgba(0,0,0,0.2) !important;
}
.st-key-lang_switcher div.stButton > button[kind="secondary"]:hover {
    background-color: #ffffff !important;
    color: #2E7D32 !important;
    box-shadow: 0 2px 6px rgba(0,0,0,0.25) !important;
}
/* A white pill with a thin green ring (tried first) read too close to the
   plain white inactive pills at this size to register as "selected" at a
   glance. Solid dark-green fill with a white ring is unambiguous either
   way: the white ring keeps it readable against the banner's own green,
   and the green fill itself pops against the grey page background once
   scrolled past the banner. */
.st-key-lang_switcher div.stButton > button[kind="primary"] {
    background-color: #1e5c22 !important;
    color: #ffffff !important;
    border: 2px solid #ffffff !important;
    box-shadow: 0 2px 6px rgba(0,0,0,0.3) !important;
}
.st-key-lang_switcher div.stButton > button[kind="primary"]:hover {
    background-color: #17481b !important;
    color: #ffffff !important;
}
@media (max-width: 600px) {
    /* Four pills at 190px wide had no choice but to wrap into a cramped 2x2
       block, right-jammed into the corner. Centering a single row instead
       needs less width per pill (no flag+code label has to share a row with
       three others), so all four fit on one line. */
    .st-key-lang_switcher { position: absolute; top: 8px; left: 50%; right: auto; transform: translateX(-50%); width: max-content; max-width: calc(100% - 16px); }
    .st-key-lang_switcher div.stButton > button { font-size: 12px !important; height: 26px !important; min-height: 26px !important; padding: 0 6px !important; }
    .st-key-lang_switcher [data-testid="stHorizontalBlock"] { gap: 4px !important; }
    /* Just the moon or sun on phones, so the row still fits */
    .st-key-lang_switcher .st-key-theme_btn [data-testid="stMarkdownContainer"] { display: none; }
    .st-key-lang_switcher .st-key-theme_btn button { padding: 0 8px !important; }
    .st-key-lang_switcher [data-testid="stColumn"]:last-child { margin-left: 4px; }
}

/* Three st.markdown calls on this page (font links, this stylesheet, the
   contact panel below) contain nothing but invisible tags or content already
   pulled out via position:fixed -- none of them should reserve a gap in
   Streamlit's vertical layout. display:contents on the outer element
   container alone isn't enough though: Streamlit wraps every markdown call
   in a couple of real (non-contents) div layers of its own first, and
   *those* still generate a flex item and consume a gap unless they're
   collapsed too, so every layer down to the actual content is targeted here. */
[data-testid="stElementContainer"]:has(link[rel="preconnect"]),
[data-testid="stElementContainer"]:has(link[rel="preconnect"]) [data-testid="stMarkdown"],
[data-testid="stElementContainer"]:has(link[rel="preconnect"]) [data-testid="stMarkdown"] > div,
[data-testid="stElementContainer"]:has(link[rel="preconnect"]) [data-testid="stMarkdownContainer"],
[data-testid="stElementContainer"]:has(style),
[data-testid="stElementContainer"]:has(style) [data-testid="stMarkdown"],
[data-testid="stElementContainer"]:has(style) [data-testid="stMarkdown"] > div,
[data-testid="stElementContainer"]:has(style) [data-testid="stMarkdownContainer"] {
    display: contents;
}
</style>
""", unsafe_allow_html=True)

# Dark mode, when picked with the switch: the same tokens, redefined
DARK_TOKENS = """
    :root {
        --page-bg: #121212;
        --card-bg: #1e1e1e;
        --text-main: #e6e6e6;
        --card-shadow: 0 2px 10px rgba(0,0,0,0.45);
        --card-shadow-hover: 0 6px 18px rgba(0,0,0,0.55);
        --border-light: #3a3a3a;
        --accent-text: #66bb6a;
        --section-band-bg: #16241a;
        --good-text: #7ddc84;
        --bad-text: #ff8a80;
        --good-bg: rgba(125,220,132,0.12);
        --bad-bg: rgba(255,138,128,0.12);
        --hero-top: #17281b;
        --hero-ink: #f1f5f1;
        --hero-line: rgba(102,187,106,0.35);
    }
    .st-key-trend_card [data-testid="stRadioOption"]:not([data-selected="true"]) > div > div > div:first-child { background-color: #9e9e9e !important; }
    .st-key-trend_card [data-testid="stRadioOption"]:not([data-selected="true"]) > div > div > div:first-child > div { background-color: var(--card-bg) !important; }
"""
if st.session_state.theme == "dark":
    st.markdown(f"<style>{DARK_TOKENS}</style>", unsafe_allow_html=True)

# -------------------------------
# 5️⃣.5 LANGUAGE SWITCHER (top right, pill toggle)

LANGUAGE_TOGGLE = [("en", "🇬🇧 EN"), ("es", "🇪🇸 ES"), ("fr", "🇫🇷 FR"), ("it", "🇮🇹 IT"), ("pt-BR", "🇧🇷 PT")]

with st.container(key="lang_switcher"):
    lang_cols = st.columns(len(LANGUAGE_TOGGLE) + 1, gap="small")
    for col, (code, label) in zip(lang_cols, LANGUAGE_TOGGLE):
        with col:
            if st.button(
                label,
                key=f"lang_btn_{code}",
                type="primary" if st.session_state.lang == code else "secondary",
                use_container_width=True,
            ) and st.session_state.lang != code:
                st.session_state.lang = code
                st.query_params["lang"] = code
                st.rerun()
    # Light/dark switch: shows the mode a tap switches to
    with lang_cols[-1]:
        to_mode = "dark" if st.session_state.theme == "light" else "light"
        label = {"en": ("Dark", "Light"), "es": ("Oscuro", "Claro"), "fr": ("Sombre", "Clair"),
                 "it": ("Scuro", "Chiaro"), "pt-BR": ("Escuro", "Claro")}[st.session_state.lang]
        if st.button(label[0] if to_mode == "dark" else label[1], icon="🌙" if to_mode == "dark" else "☀️", key="theme_btn",
                     type="secondary", use_container_width=True):
            st.session_state.theme = to_mode
            st.query_params["theme"] = to_mode
            st.rerun()

# -------------------------------
# 6️⃣ LEAGUES

# (internal key, two-line pill label, clean single-line label for the header below).
# Every pill is forced into the same "name / code" shape on purpose -- before this,
# pills were sized by whatever their label happened to wrap to, which made some
# look bigger than others. "ENG2" (not "ENG 2") to match the punctuation-free,
# compact code style of the other tags.
LEAGUES = [
    ("premierleague_england", "**Premier League**\n\nENG", "Premier League (ENG)"),
    ("championship_england", "**Championship**\n\nENG2", "Championship (ENG2)"),
    ("seriea_italy", "**Serie A**\n\nITA", "Serie A (ITA)"),
    ("laliga_spain", "**La Liga**\n\nESP", "La Liga (ESP)"),
    ("bundesliga_germany", "**Bundesliga**\n\nGER", "Bundesliga (GER)"),
    ("ligue1_france", "**Ligue 1**\n\nFRA", "Ligue 1 (FRA)"),
    ("eredivisie_netherlands", "**Eredivisie**\n\nNED", "Eredivisie (NED)"),
    ("primeiraliga_portugal", "**Primeira Liga**\n\nPOR", "Primeira Liga (POR)"),
    ("seriea_brazil", "**Serie A**\n\nBRA", "Serie A (BRA)"),
]
league_header_labels = {key: header for key, pill, header in LEAGUES}

DEFAULT_LEAGUE_KEY = "premierleague_england"

# -------------------------------
# 7️⃣ HERO SECTION

BYLINE_LINK = '<a href="https://www.linkedin.com/in/victoria-friss-de-kereki/" target="_blank">Victoria Friss de Kereki</a>'
st.markdown(
    f'<div class="hero-banner">'
    f'<div class="hero-inner"><div class="hero-copy">'
    f'<h1>{t("hero_title")}</h1>'
    f'<p class="hero-lead">{t("hero_lead")}</p>'
    f'<p class="hero-description">{t("hero_description")}</p>'
    # Byline: the name links to LinkedIn; the other contact links are in About Me
    f'<p class="hero-meta">{t("hero_byline").replace("Victoria Friss de Kereki", BYLINE_LINK)}</p>'
    f'</div></div></div>',
    unsafe_allow_html=True,
)

# -------------------------------
# 8️⃣ LEAGUE SELECTION



# Built from plain st.button + st.columns rather than st.segmented_control --
# see the CSS comment above for why. st.columns naturally divides the full
# available width evenly, which is also what gives this the same width as the
# table below without any CSS width-fighting.
# The chosen league also lives in the page URL (?league=laliga_spain), so a
# refresh keeps it and a shared link opens straight on that league.
if "selected_league" not in st.session_state:
    url_league = st.query_params.get("league")
    st.session_state.selected_league = url_league if url_league in league_header_labels else DEFAULT_LEAGUE_KEY

league_cols = st.columns(len(LEAGUES))
for col, (key, pill_label, header_label) in zip(league_cols, LEAGUES):
    with col:
        is_active = st.session_state.selected_league == key
        if st.button(
            pill_label,
            key=f"league_btn_{key}",
            type="primary" if is_active else "secondary",
            use_container_width=True,
        ):
            st.session_state.selected_league = key
            st.query_params["league"] = key
            st.rerun()

league = st.session_state.selected_league
selected_display_name = league_header_labels[league]

# Browser tab names the league ("La Liga · Football League Simulator"), in the
# page's language, so open tabs and shared links say which league they're on.
st.set_page_config(page_title=f'{selected_display_name.split(" (")[0]} · {t("hero_title")}')


# -------------------------------
# 9️⃣ LOAD SIMULATION DATA

with st.spinner(t("loading_spinner")):
    position_distribution_pct_all = load_simulation_data()

if not position_distribution_pct_all:
    st.warning(t("data_not_ready"))
else:
    pct_file = "data/precomputed_pos_pct.pkl"
    last_updated_file = "data/last_updated.txt"
    if os.path.exists(last_updated_file):
        with open(last_updated_file) as f:
            run_dt = datetime.strptime(f.read().strip(), "%Y-%m-%d %H:%M:%S UTC").replace(tzinfo=timezone.utc)
    else:
        run_dt = datetime.fromtimestamp(os.path.getmtime(pct_file), tz=timezone.utc)
    # Exact time in the visitor's own time zone (from their browser), labelled
    # "BST" / "CET" where the zone has a name, "UTC−3" where it doesn't; plain
    # UTC if the browser didn't send one.
    local_dt, tz_label = run_dt, "UTC"
    try:
        local_dt = run_dt.astimezone(ZoneInfo(st.context.timezone))
        tz_label = local_dt.strftime("%Z")
        if not tz_label.isalpha():
            offset = local_dt.utcoffset().total_seconds() / 3600
            sign = "+" if offset > 0 else "\u2212"
            tz_label = "UTC" if offset == 0 else f"UTC{sign}{abs(offset):g}"
    except Exception:
        pass
    formatted_date = format_run_date(local_dt, st.session_state.lang)
    st.markdown(
        # Compact status pill: "Updated 6 hours ago" first, exact time muted after.
        # The dot turns amber once the data is over 36h old (the pipeline runs
        # daily), so a missed run is visible without reading the date.
        f'<div class="status-wrap"><div class="status-banner{" stale" if datetime.now(timezone.utc) - run_dt > timedelta(hours=36) else ""}" title="{t("last_run", date=formatted_date).replace(" UTC", " " + tz_label)}">'
        f'<span class="status-dot"></span><b>{t("updated_ago", ago=format_time_ago(run_dt))}</b>'
        f'<span class="status-sep">·</span><span class="status-date">{formatted_date} {tz_label}</span></div></div>',
        unsafe_allow_html=True
    )

# -------------------------------
# 10️⃣ PREPARE DATAFRAME

if position_distribution_pct_all and league in position_distribution_pct_all:
    pos_pct_df = position_distribution_pct_all[league].copy()
    # A simulated league keeps POS..PTS in its index; a finished one is saved as
    # its final table with them as columns already, and a plain row index that
    # mustn't become a column
    pos_pct_df = pos_pct_df.reset_index(drop="TEAM" in pos_pct_df.columns)
else:
    pos_pct_df = pd.DataFrame(columns=["POS","TEAM","GP","PTS"])

if isinstance(pos_pct_df.columns, pd.MultiIndex):
    pos_pct_df.columns = [str(c) for c in pos_pct_df.columns]

for col in ["POS","TEAM","GP","PTS"]:
    if col not in pos_pct_df.columns:
        if col == "POS":
            pos_pct_df[col] = np.arange(1, len(pos_pct_df)+1)
        elif col in ["GP","PTS"]:
            pos_pct_df[col] = 0
        else:
            pos_pct_df[col] = ""

pos_pct_df["TEAM"] = pos_pct_df["TEAM"].astype(str)
pos_pct_df["POS"] = pos_pct_df["POS"].astype(int)
pos_pct_df["GP"] = pos_pct_df["GP"].astype(int)
pos_pct_df["PTS"] = pos_pct_df["PTS"].astype(int)

# Goal difference isn't in the simulation output, but the league table saved alongside it has
# it. Kept numeric here; the table shows "8" / "0" / "−3" with a true minus sign, blank if a team
# can't be matched.
_table_file = f"data/league_table/{league}.csv"
if os.path.exists(_table_file) and "GD" not in pos_pct_df.columns:
    try:
        _tbl = pd.read_csv(_table_file)
        # Same name mapping the pipeline applies to the standings (e.g. ESPN's "Deportivo" -> "Deportivo La Coruña"),
        # so every team in the simulation finds its row
        try:
            import importlib.util
            _spec = importlib.util.spec_from_file_location("dataset_processing", "2_dataset_processing.py")
            _dp = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_dp)
            _tbl["team"] = _tbl["team"].replace(_dp.mappings.get(league, {}))
        except Exception:
            pass
        _tbl = _tbl.drop_duplicates("team").set_index("team")
        pos_pct_df.insert(pos_pct_df.columns.get_loc("GP") + 1, "GD", pos_pct_df["TEAM"].map(_tbl["gd"]).astype("Int64"))
        # Brazil also shows wins, before goal difference: the Brasileirão ranks
        # teams level on points by wins first, then goal difference
        if league == "seriea_brazil":
            pos_pct_df.insert(pos_pct_df.columns.get_loc("GP") + 1, "W", pos_pct_df["TEAM"].map(_tbl["w"]).astype("Int64"))
    except Exception:
        pass
if "GD" not in pos_pct_df.columns:   # the frozen-column CSS assumes 5 leading columns, so always have one
    pos_pct_df.insert(pos_pct_df.columns.get_loc("GP") + 1, "GD", pd.array([pd.NA] * len(pos_pct_df), dtype="Int64"))
# Standard league-table order: games played, goal difference, then points last
_lead = [c for c in ["POS", "TEAM", "GP", "W", "GD", "PTS"] if c in pos_pct_df.columns]
pos_pct_df = pos_pct_df[_lead + [c for c in pos_pct_df.columns if c not in _lead]]

# How far into the season the league is: a double round-robin is 2 x (teams - 1)
# games, and the furthest-along team's games played is the current matchday.
# Tells people how much the predictions can still move.
season_progress = ""
if len(pos_pct_df):
    total_games = 2 * (len(pos_pct_df) - 1)
    matchday = int(pos_pct_df["GP"].max())
    season_progress = f'<div class="season-progress">{t("season_progress", md=matchday, total=total_games, left=total_games - matchday)}</div>'

st.markdown(f"""
<div style="text-align:center; margin: 0 0 0.25rem;">
    <h2 class="results-heading">{selected_display_name.split(" (")[0]}</h2>
    {season_progress}
</div>
""", unsafe_allow_html=True)

# -------------------------------
# 10️⃣.5 HEADLINE CARDS (title race, race for the top places, relegation)

zones = LEAGUE_ZONES.get(league, {})
pos_cols = [c for c in pos_pct_df.columns if str(c).isdigit()]

def zone_pct(first, last):
    return pos_pct_df[[c for c in pos_cols if first <= int(c) <= last]].sum(axis=1)

# Change in each card's chance over the last 7 days, from the saved runs
data_version = os.path.getmtime("data/last_updated.txt") if os.path.exists("data/last_updated.txt") else None
history = load_history(league, data_version)
changes, base_day, final_week = week_changes(history)
delta_tip = html.escape(t("delta_tip", date=short_date(base_day, st.session_state.lang))) if base_day is not None else ""

def metric_changes(metric):
    if changes is None or metric not in changes.index.get_level_values("metric"):
        return {}
    return changes.xs(metric, level="metric").to_dict()

def change_badge(delta, bad_when_up):
    # Moves under half a point are mostly simulation noise, so they get no arrow
    if delta is None or abs(delta) < 0.5:
        return ""
    good = (delta < 0) if bad_when_up else (delta > 0)
    return (f'<span class="delta {"good" if good else "bad"}" title="{delta_tip}">'
            f'{"▲" if delta > 0 else "▼"}{abs(delta):.1f}</span>')

def headline_rows(probs, cutoff_after=None, cutoff_label="", deltas=None, bad_when_up=False):
    rows = []
    for rank, (i, p) in enumerate(probs.items(), start=1):
        team = pos_pct_df.at[i, "TEAM"]
        rows.append(
            f'<div class="headline-row"><span class="team">{html.escape(short_name(team))}</span>'
            f'<span class="pct">{change_badge((deltas or {}).get(team), bad_when_up)}{"&lt;0.1" if 0 < p < 0.1 else f"{p:.1f}"}%</span>'
            f'<div class="headline-bar"><span style="width:{min(p, 100):.1f}%"></span></div></div>'
        )
        if rank == cutoff_after and rank < len(probs):
            rows.append(f'<div class="headline-cutoff">{cutoff_label}</div>')
    return "".join(rows)

# Each card shows its three teams and expands on click to a longer list. Built
# on a hidden checkbox + <label> (the whole card is the label, so a tap
# anywhere toggles it -- works on phones, where there's no hover) rather than
# <details>, which can't be stretched to match its neighbours' height. The
# expanded list replaces the short one rather than adding below it, because
# for the race cards it's a different slice: the full ranking from 1st, with
# the cut-off marked.
def headline_card(card_id, css_class, title, sub, short_probs, long_probs, cutoff_after=None, cutoff_label="", metric=None):
    deltas, bad_when_up = metric_changes(metric), metric == "relegation"
    short_html = headline_rows(short_probs, deltas=deltas, bad_when_up=bad_when_up)
    # A decided card's longer list holds no one new, so it gets no "Show more".
    if len(long_probs) <= len(short_probs):
        return (
            f'<div class="headline-card {css_class}"><div class="headline-label">'
            f'<div class="headline-title">{title}</div><div class="headline-sub">{sub}</div>'
            f'<div class="headline-short">{short_html}</div>'
            f'</div></div>'
        )
    return (
        f'<div class="headline-card {css_class}">'
        f'<input type="checkbox" id="{card_id}" class="headline-check">'
        f'<label for="{card_id}" class="headline-label">'
        f'<div class="headline-title">{title}</div><div class="headline-sub">{sub}</div>'
        f'<div class="headline-short">{short_html}</div>'
        f'<div class="headline-long">{headline_rows(long_probs, cutoff_after, cutoff_label, deltas, bad_when_up)}</div>'
        f'<span class="headline-toggle"><span class="more">{t("card_show_more")} ▾</span>'
        f'<span class="less">{t("card_show_less")} ▴</span></span>'
        f'</label></div>'
    )

if pos_cols and zones:
    top_first, top_last = zones["top"]
    # The race card shows the teams either side of the cut-off (e.g. the 3rd
    # to 6th most likely to finish top 4), not the top teams again --
    # those are usually near-certain and already in the title card.
    # Teams with no chance at all are left out, so a card lists fewer teams
    # when fewer are still in that race (a 0% team would only be an
    # arbitrary pick among the ties, e.g. 2nd-placed Palmeiras on the
    # relegation card).
    def ranked(probs):
        return probs[probs > 0].sort_values(ascending=False)
    race = ranked(zone_pct(top_first, top_last))
    # A race card shows the teams either side of the cut-off. Once no team
    # outside the cut-off can still get in, the race is decided and the card
    # shows the teams that made it instead, from the top.
    def race_short(probs, last):
        return probs.head(last) if len(probs) <= last else probs.iloc[max(last - 2, 0):last + 2]
    def race_sub(last, probs=None):
        probs = race if probs is None else probs
        return t("card_race_sub_settled" if len(probs) <= last else "card_race_sub", n=last)
    rel_probs = ranked(zone_pct(*zones["relegation"]))
    # Each card shows four teams before "Show more", or as many as there are
    # relegation places if that's more. The title card keeps its rows even
    # at 0%: teams with no title chance fill them in league-table order.
    rel_short = rel_probs.head(max(4, zones["relegation"][1] - zones["relegation"][0] + 1))
    title_n = max(4, len(rel_short), len(race_short(race, top_last)))
    _title = zone_pct(1, 1)
    title_probs = _title.loc[pd.DataFrame({"p": _title, "pos": pos_pct_df["POS"]})
                             .sort_values(["p", "pos"], ascending=[False, True]).index]
    title_long = title_probs.head(max(title_n, min(8, int((title_probs > 0).sum()))))
    # Like a race card, the title and relegation cards say "Decided" once no
    # other team can still change the outcome, and then list only the teams
    # it's decided for (the champion, or the relegated teams).
    rel_places = zones["relegation"][1] - zones["relegation"][0] + 1
    title_decided = int((title_probs > 0).sum()) == 1
    rel_decided = len(rel_probs) <= rel_places
    if title_decided:
        title_short = title_long = title_probs.head(1)
    else:
        title_short = title_probs.head(title_n)
    cards = [
        headline_card(f"hc-{league}-title", "", t("card_title_title"),
                      t("card_title_sub_settled" if title_decided else "card_title_sub"),
                      title_short, title_long, metric="title"),
        headline_card(f"hc-{league}-race", "", t(f"card_race_title_{zones['top_kind']}"), race_sub(top_last),
                      race_short(race, top_last), race.head(top_last + 6),
                      cutoff_after=top_last, cutoff_label=t("card_cutoff", n=top_last), metric="top"),
    ]
    # Leagues with promotion play-offs (the Championship) also get a play-off
    # race: same edge-of-the-cut-off idea, for a top-6 finish.
    if "top_playoff" in zones:
        po_last = zones["top_playoff"][1]
        playoff_race = ranked(zone_pct(1, po_last))
        cards.append(headline_card(f"hc-{league}-playoff", "", t("card_playoff_title"), race_sub(po_last, playoff_race),
                                   race_short(playoff_race, po_last), playoff_race.head(po_last + 6),
                                   cutoff_after=po_last, cutoff_label=t("card_cutoff", n=po_last), metric="playoff"))
    cards += [
        # Subtitle names the exact positions counted; where a relegation
        # play-off spot exists (e.g. Eredivisie 16th) it says "direct" relegation
        headline_card(f"hc-{league}-relegation", "relegation", t("card_rel_title"),
                      t("card_rel_sub_settled_playoff" if "rel_playoff" in zones else "card_rel_sub_settled")
                      if rel_decided else
                      t("card_rel_sub_playoff", first=zones["relegation"][0], last=zones["relegation"][1])
                      if "rel_playoff" in zones else
                      t("card_rel_sub", first=zones["relegation"][0], last=zones["relegation"][1]),
                      rel_short, rel_probs.head(rel_places if rel_decided else 8), metric="relegation"),
    ]
    # Biggest changes: the week's largest moves, whether or not the team is
    # also on another card. A move counts when it's at least 3 points
    # (smaller ones are mostly simulation noise), in a race that's still open
    # (the chance is between 5% and 95% before or after).
    # Each team appears once, with its biggest such move; a bigger relegation
    # chance is bad news, so it's red.
    if changes is not None and len(changes):
        latest = history[history["day"] == history["day"].max()].set_index(["team", "metric"])["pct"]
        moves = []
        for team, team_changes in changes.groupby(level="team"):
            options = []
            for (_, metric), delta in team_changes.items():
                now = latest.get((team, metric))
                if now is None or abs(delta) < 3:
                    continue
                if not (5 <= now <= 95 or 5 <= now - delta <= 95):
                    continue
                options.append((abs(delta), team, metric, delta, now))
            if options:
                moves.append(max(options))
        moves.sort(reverse=True)
        def mover_rows(rows):
            return "".join(
                # Same shape as the other cards' rows: name and number on top,
                # and in place of their bar, what moved, from and to
                f'<div class="mover-row"><span class="team">{html.escape(short_name(team))}</span>'
                f'<span class="mv-delta {"bad" if (delta > 0) == (metric == "relegation") else "good"}">'
                f'{"▲" if delta > 0 else "▼"}{abs(delta):.1f}</span>'
                f'<span class="mv-what">{metric_label(league, metric)} · {now - delta:.1f}% → {now:.1f}%</span></div>'
                for _, team, metric, delta, now in rows
            )
        if moves:
            cards.append(
                f'<div class="headline-card movers"><input type="checkbox" id="hc-{league}-movers" class="headline-check">'
                f'<label for="hc-{league}-movers" class="headline-label">'
                f'<div class="headline-title">{t("card_movers_title")}</div><div class="headline-sub">{t("card_movers_sub_final" if final_week else "card_movers_sub")}</div>'
                f'<div class="headline-short">{mover_rows(moves[:4])}</div>'
                f'<div class="headline-long">{mover_rows(moves[:8])}</div>'
                + (f'<span class="headline-toggle"><span class="more">{t("card_show_more")} ▾</span>'
                   f'<span class="less">{t("card_show_less")} ▴</span></span>' if len(moves) > 4 else "")
                + '</label></div>'
            )
    delta_note = (f'<div class="delta-note">{t("delta_note_final" if final_week else "delta_note", date=short_date(base_day, st.session_state.lang))}</div>'
                  if base_day is not None else "")
    layout = {4: " four", 5: " five"}.get(len(cards), "")
    st.markdown(f'<div class="headline-cards{layout}">{"".join(cards)}</div>{delta_note}', unsafe_allow_html=True)

# -------------------------------
# 11️⃣ STYLE AND DISPLAY TABLE

_labels = dict(COLUMN_LABELS[st.session_state.lang])
_labels["W"] = WINS_LABEL[st.session_state.lang]
styled_table, num_cols = style_probabilities_table(pos_pct_df, column_labels=_labels, zones=zones)
zone_legend = "".join(
    f'<span><span class="swatch" style="background:{ZONE_COLORS[zone]}"></span>'
    f'{t("zone_" + zones["top_kind"]) if zone == "top" else t("zone_" + zone)}</span>'
    for zone in ZONE_COLORS if zone in zones
)
zone_legend = (f'<div class="zone-legend">{zone_legend}' + (f'<span class="zone-note">{t("zones_note")}</span>' if zone_legend else "")
               + f'<span class="table-note">{t("table_caption")}</span></div>')
st.markdown(
    f'<div class="table-card"><div class="table-wrapper{" six-lead" if "W" in pos_pct_df.columns else ""}">{add_cell_tooltips(styled_table.to_html(escape=False), pos_pct_df, load_recent_form(league, data_version), load_next_games(league, data_version))}</div>{zone_legend}</div>',
    unsafe_allow_html=True
)

# -------------------------------
# 1️⃣3️⃣ SEASON TREND
# Drawn in the browser with Vega-Embed rather than st.altair_chart: Streamlit
# converts chart data through pyarrow, and with NumPy pinned below 2 that
# conversion crashed the whole server (a segfault, not an error) in testing.
# The frame follows the visitor's light or dark setting like the rest of the page.
def trend_chart_html(chart_light, chart_dark):
    major = alt.SCHEMA_VERSION.lstrip("v").split(".")[0]
    vega, embed = {"5": ("5", "6"), "6": ("6", "7")}.get(major, ("6", "7"))
    return f"""<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<script src="https://cdn.jsdelivr.net/npm/vega@{vega}"></script>
<script src="https://cdn.jsdelivr.net/npm/vega-lite@{major}"></script>
<script src="https://cdn.jsdelivr.net/npm/vega-embed@{embed}"></script>
<style>
html, body {{ margin: 0; background: transparent; font-family: Inter, Roboto, Arial, sans-serif; }}
#chart {{ width: 100%; }}
#vg-tooltip-element {{ font-family: Inter, Roboto, Arial, sans-serif; font-size: 13px; border-radius: 8px; }}
#vg-tooltip-element td.key {{ padding-right: 14px; }}
#vg-tooltip-element td.value {{ text-align: right; font-variant-numeric: tabular-nums; }}
</style></head><body><div id="chart"></div><script>
const dark = {'true' if st.session_state.theme == 'dark' else 'false'};
const ink = dark ? "#c9c9c9" : "#555555", grid = dark ? "#333333" : "#ececec";
const spec = dark ? {chart_dark.to_json()} : {chart_light.to_json()};
// Sized to the width it's drawn at: fewer date labels, a shorter chart and a
// legend that wraps on phones, so everything fits the frame
const narrow = document.body.clientWidth < 560;
if (narrow) spec.height = 290;
spec.config = Object.assign(spec.config || {{}}, {{
  background: null, font: "Inter, Roboto, Arial, sans-serif", view: {{stroke: null}},
  axis: {{labelColor: ink, labelFontSize: 12, domain: false, ticks: false, gridColor: grid}},
  axisX: {{tickCount: narrow ? 4 : 7, labelOverlap: "greedy", labelFlush: true, labelSeparation: 8, labelPadding: 10}},
  legend: {{labelColor: ink, columns: narrow ? 2 : 6, labelLimit: narrow ? 125 : 220}}, rule: {{color: ink}}, text: {{color: ink}}
}});
vegaEmbed("#chart", spec, {{actions: false, renderer: "svg", tooltip: {{theme: dark ? "dark" : "light"}}}});
</script></body></html>"""


# Each team's chance of the title, the top places or relegation after every
# day's last update this season. Starts with the teams most likely to finish
# there now; any team can be added.
TREND_COLORS = ["#0072B2", "#E69F00", "#009E73", "#CC79A7", "#D55E00", "#56B4E9", "#8C6D31", "#7F7F7F"]

# Club colours for the trend chart: (main colour, second colour). The chart uses
# the main colour unless it's hard to see on the page (white or yellow on the
# light page, black or navy on the dark one) or too close to a team already
# drawn; then the second colour; then a standard chart colour. Teams left out
# just get a standard chart colour.
TEAM_COLORS = {
    # Premier League
    "Arsenal": ("#EF0107", "#063672"), "Manchester City": ("#6CABDD", "#1C2C5B"),
    "Brighton & Hove Albion": ("#0057B8", "#FFCD00"), "Chelsea": ("#034694", "#DBA111"),
    "Liverpool": ("#C8102E", "#00B2A9"), "Brentford": ("#E30613", "#FBB800"),
    "AFC Bournemouth": ("#DA291C", "#000000"), "Tottenham Hotspur": ("#132257", "#FFFFFF"),
    "Aston Villa": ("#670E36", "#95BFE5"), "Hull City": ("#F5A12D", "#000000"),
    "Leeds United": ("#FFFFFF", "#1D428A"), "Newcastle United": ("#241F20", "#FFFFFF"),
    "Ipswich Town": ("#3A64A3", "#FFFFFF"), "Everton": ("#003399", "#FFFFFF"),
    "Fulham": ("#FFFFFF", "#000000"), "Coventry City": ("#59CBE8", "#1C1C1C"),
    "Manchester United": ("#DA291C", "#FBE122"), "Crystal Palace": ("#1B458F", "#C4122E"),
    "Nottingham Forest": ("#DD0000", "#FFFFFF"), "Sunderland": ("#EB172B", "#000000"),
    # Championship
    "Middlesbrough": ("#E11B22", "#FFFFFF"), "Swansea City": ("#FFFFFF", "#000000"),
    "Wolverhampton Wanderers": ("#FDB913", "#231F20"), "West Bromwich Albion": ("#122F67", "#FFFFFF"),
    "Southampton": ("#D71920", "#FFFFFF"), "Birmingham City": ("#1E3E8A", "#FFFFFF"),
    "Stoke City": ("#E03A3E", "#FFFFFF"), "West Ham United": ("#7A263A", "#1BB1E7"),
    "Queens Park Rangers": ("#1D5BA4", "#FFFFFF"), "Sheffield United": ("#EE2737", "#000000"),
    "Portsmouth": ("#001489", "#FFFFFF"), "Millwall": ("#001D5E", "#FFFFFF"),
    "Blackburn Rovers": ("#009EE0", "#FFFFFF"), "Bristol City": ("#E21A23", "#FFFFFF"),
    "Norwich City": ("#FFF200", "#00A650"), "Lincoln City": ("#E31B23", "#000000"),
    "Cardiff City": ("#0070B5", "#D11524"), "Wrexham": ("#C8102E", "#FFFFFF"),
    "Bolton Wanderers": ("#FFFFFF", "#263C7E"), "Charlton Athletic": ("#D4021D", "#FFFFFF"),
    "Watford": ("#FBEE23", "#ED2127"), "Burnley": ("#6C1D45", "#99D6EA"),
    "Derby County": ("#FFFFFF", "#000000"), "Preston North End": ("#FFFFFF", "#0B2C5F"),
    # Serie A
    "Lazio": ("#87D8F7", "#1B3D6D"), "Internazionale": ("#0068A8", "#000000"),
    "AS Roma": ("#8E1F2F", "#F0BC42"), "Como": ("#003DA5", "#FFFFFF"),
    "AC Milan": ("#FB090B", "#000000"), "Frosinone": ("#FBE122", "#00438C"),
    "Juventus": ("#000000", "#FFFFFF"), "Napoli": ("#12A0D7", "#003C82"),
    "Bologna": ("#A21C26", "#1A2F48"), "Torino": ("#8A1E03", "#FFFFFF"),
    "Genoa": ("#AD1919", "#002D72"), "Cagliari": ("#B01E2B", "#002350"),
    "Atalanta": ("#1E71B8", "#000000"), "Lecce": ("#F7D117", "#D31E25"),
    "Sassuolo": ("#00A752", "#000000"), "Monza": ("#E30613", "#FFFFFF"),
    "Fiorentina": ("#592C82", "#FFFFFF"), "Parma": ("#FFD200", "#003D7C"),
    "Udinese": ("#000000", "#FFFFFF"), "Venezia": ("#F37021", "#00753E"),
    # La Liga
    "Barcelona": ("#A50044", "#004D98"), "Atlético Madrid": ("#CB3524", "#272E61"),
    "Real Madrid": ("#FFFFFF", "#00529F"), "Real Betis": ("#00954C", "#FFFFFF"),
    "Real Sociedad": ("#0067B1", "#FFFFFF"), "Sevilla": ("#FFFFFF", "#D71920"),
    "Athletic Club": ("#EE2523", "#FFFFFF"), "Villarreal": ("#FFE667", "#005187"),
    "Celta Vigo": ("#8AC3EE", "#E5254E"), "Alavés": ("#0761AF", "#FFFFFF"),
    "Rayo Vallecano": ("#E53027", "#FFFFFF"), "Getafe": ("#005999", "#FFFFFF"),
    "Deportivo La Coruña": ("#1B5DAA", "#FFFFFF"), "Espanyol": ("#007FC8", "#FFFFFF"),
    "Osasuna": ("#D91A21", "#0A346F"), "Racing Santander": ("#00824A", "#FFFFFF"),
    "Elche": ("#05642C", "#FFFFFF"), "Levante": ("#B5104D", "#004B98"),
    "Valencia": ("#FFFFFF", "#F18E00"), "Málaga": ("#0D5AA7", "#FFFFFF"),
    # Bundesliga
    "Bayern Munich": ("#DC052D", "#0066B2"), "Borussia Dortmund": ("#FDE100", "#000000"),
    "SC Freiburg": ("#E3000F", "#000000"), "RB Leipzig": ("#DD0741", "#001F47"),
    "Werder Bremen": ("#1D9053", "#FFFFFF"), "Bayer Leverkusen": ("#E32221", "#000000"),
    "Eintracht Frankfurt": ("#E1000F", "#000000"), "Mainz": ("#C3141E", "#FFFFFF"),
    "FC Augsburg": ("#BA3733", "#46714D"), "VfB Stuttgart": ("#FFFFFF", "#E32219"),
    "TSG Hoffenheim": ("#1C63B7", "#FFFFFF"), "FC Cologne": ("#ED1C24", "#FFFFFF"),
    "SC Paderborn 07": ("#10206B", "#000000"), "Hamburg SV": ("#0A3F86", "#FFFFFF"),
    "1. FC Union Berlin": ("#EB1923", "#FFFFFF"), "Schalke 04": ("#004D9D", "#FFFFFF"),
    "Borussia Mönchengladbach": ("#000000", "#00A651"),
    # Ligue 1
    "Paris Saint-Germain": ("#004170", "#DA291C"), "Lille": ("#E01E13", "#1E2D5C"),
    "Lyon": ("#FFFFFF", "#14387F"), "Paris FC": ("#1D2E5C", "#FFFFFF"),
    "Stade Rennais": ("#E13327", "#000000"), "Marseille": ("#2FAEE0", "#FFFFFF"),
    "AS Monaco": ("#E51B22", "#FFFFFF"), "Nice": ("#E2001A", "#000000"),
    "Lens": ("#FFE600", "#EC1C24"), "Lorient": ("#F58113", "#000000"),
    "Toulouse": ("#5B2C83", "#FFFFFF"), "Strasbourg": ("#009FE3", "#FFFFFF"),
    "AJ Auxerre": ("#FFFFFF", "#0062A9"), "Brest": ("#E2001A", "#FFFFFF"),
    "Angers": ("#000000", "#FFFFFF"), "Troyes": ("#005CA4", "#FFFFFF"),
    "Le Mans": ("#DA291C", "#F7D117"), "Le Havre AC": ("#6CB4E4", "#1B2A4E"),
    # Eredivisie
    "Feyenoord Rotterdam": ("#E30613", "#FFFFFF"), "Ajax Amsterdam": ("#D2122E", "#FFFFFF"),
    "PSV Eindhoven": ("#ED1C24", "#FFFFFF"), "FC Twente": ("#E3000F", "#FFFFFF"),
    "AZ Alkmaar": ("#DB0021", "#FFFFFF"), "Fortuna Sittard": ("#FFE500", "#009A44"),
    "Heerenveen": ("#005FAE", "#FFFFFF"), "FC Groningen": ("#2E9B48", "#FFFFFF"),
    "SC Cambuur": ("#FFD200", "#004A9F"), "Go Ahead Eagles": ("#E30613", "#FFD700"),
    "Sparta Rotterdam": ("#E30613", "#FFFFFF"), "FC Utrecht": ("#E30613", "#FFFFFF"),
    "NEC Nijmegen": ("#D51F26", "#00843D"), "PEC Zwolle": ("#0071BC", "#00A651"),
    "Excelsior": ("#E30613", "#000000"), "Telstar": ("#E30613", "#FFFFFF"),
    "ADO Den Haag": ("#00A650", "#FFD700"), "Willem II": ("#DA291C", "#003DA5"),
    # Primeira Liga
    "FC Porto": ("#003893", "#FFFFFF"), "Benfica": ("#E83030", "#FFFFFF"),
    "Sporting CP": ("#008057", "#FFFFFF"), "Santa Clara": ("#E30613", "#FFFFFF"),
    "Arouca": ("#F5D300", "#002E6D"), "Gil Vicente": ("#D71920", "#1D428A"),
    "Braga": ("#E30613", "#FFFFFF"), "Moreirense": ("#00824A", "#FFFFFF"),
    "FC Famalicao": ("#1E4C9A", "#FFFFFF"), "Vitória de Guimaraes": ("#FFFFFF", "#000000"),
    "Maritimo": ("#00843D", "#D71920"), "Rio Ave": ("#009A49", "#FFFFFF"),
    "C.D. Nacional": ("#000000", "#FFFFFF"), "Estoril": ("#FFD700", "#003DA5"),
    # Série A (Brazil)
    "Flamengo": ("#C4161C", "#000000"), "Palmeiras": ("#006437", "#FFFFFF"),
    "Cruzeiro": ("#2F529E", "#FFFFFF"), "Fluminense": ("#870A28", "#00613C"),
    "Athletico Paranaense": ("#C8102E", "#000000"), "Bahia": ("#005BAA", "#D71920"),
    "Atlético-MG": ("#000000", "#FFFFFF"), "Santos": ("#FFFFFF", "#000000"),
    "Red Bull Bragantino": ("#DA1F3D", "#FFFFFF"), "São Paulo": ("#FFFFFF", "#D71920"),
    "Coritiba": ("#00544E", "#FFFFFF"), "Botafogo": ("#000000", "#FFFFFF"),
    "Vasco da Gama": ("#000000", "#E30613"), "Vitória": ("#E30613", "#000000"),
    "Grêmio": ("#0D80BF", "#000000"), "Mirassol": ("#FFDD00", "#00843D"),
    "Corinthians": ("#FFFFFF", "#000000"), "Internacional": ("#E5050F", "#FFFFFF"),
    "Remo": ("#1B2B6B", "#FFFFFF"), "Chapecoense": ("#00843D", "#FFFFFF"),
}

def _luminance(hex_color):
    def channel(c):
        c = c / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (int(hex_color[i:i + 2], 16) for i in (1, 3, 5))
    return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b)

def _lab(hex_color):
    def channel(c):
        c = c / 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (channel(int(hex_color[i:i + 2], 16)) for i in (1, 3, 5))
    x, y, z = ((0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.9505, 0.2126 * r + 0.7152 * g + 0.0722 * b,
               (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.089)
    f = lambda t: t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116
    return 116 * f(y) - 16, 500 * (f(x) - f(y)), 200 * (f(y) - f(z))

def _too_close(a, b):
    return sum((p - q) ** 2 for p, q in zip(_lab(a), _lab(b))) ** 0.5 < 25

def team_line_colors(teams, dark):
    """One colour per team, in order: its own colours where they show up on the
    page and don't clash with another team's, then chart colours for the rest."""
    visible = (lambda c: _luminance(c) > 0.06) if dark else (lambda c: _luminance(c) < 0.55)
    chosen = [None] * len(teams)
    for i, team in enumerate(teams):
        chosen[i] = next((c for c in TEAM_COLORS.get(team, ())
                          if visible(c) and not any(o and _too_close(c, o) for o in chosen)), None)
    for i in range(len(teams)):
        if chosen[i] is None:
            chosen[i] = next((c for c in TREND_COLORS if not any(o and _too_close(c, o) for o in chosen)),
                             TREND_COLORS[i % len(TREND_COLORS)])
    return chosen


with st.container(key="trend_card"):
    st.markdown(
        f'<div class="trend-head">'
        f'<h3 class="trend-title">{t("trend_title")}</h3><p class="trend-sub">{t("trend_sub")}</p></div>',
        unsafe_allow_html=True,
    )
    metrics = league_metrics(league)
    if not metrics or history["day"].nunique() < 2:
        st.caption(t("trend_empty"))
    else:
        metric = st.radio(t("trend_title"), list(metrics), format_func=lambda m: metric_label(league, m),
                          horizontal=True, key=f"trend_metric_{league}", label_visibility="collapsed")
        data = history[history["metric"] == metric]
        now = data[data["day"] == data["day"].max()].set_index("team")["pct"].sort_values(ascending=False)
        defaults = list(now[now >= 0.5].index[:5]) or list(now.index[:2])
        # Once the race is over every chance is 100% or 0%: show the teams that
        # made it plus the two that missed out with the highest chance at any
        # point this season (none that never got above 1%)
        if now.isin([0, 100]).all():
            made = list(now[now == 100].index)
            peak = data.groupby("team")["pct"].max().drop(made, errors="ignore")
            defaults = made + list(peak[peak > 1].sort_values(ascending=False).index[:2])
        options = [team for team in pos_pct_df["TEAM"] if team in now.index]
        teams = st.multiselect(t("trend_teams"), options, default=[team for team in defaults if team in options],
                               max_selections=len(TREND_COLORS), format_func=short_name, key=f"trend_teams_{league}_{metric}")
        if teams:
            data = data[data["team"].isin(teams)].sort_values(["team", "day"])
            top = min(100, max(10, np.ceil(data["pct"].max() * 1.1 / 10) * 10))
            # The odds keep moving with or without games, so each run is joined
            # straight to the next, through breaks too (Brazil's World Cup had no
            # runs). The line only breaks where games were played for more than 3
            # days without a run.
            match_days = sorted(load_match_days(league, data_version))
            rows = []
            for team, team_rows in data.groupby("team", sort=False):
                stretch, prev = 0, None
                for day, pct in zip(team_rows["day"], team_rows["pct"]):
                    if prev is not None and (day - prev).days > 1:
                        first_game = next((d for d in match_days if prev < d < day), None)
                        if first_game is not None and (day - first_game).days > 3:
                            stretch += 1
                    rows.append((day, team, pct, stretch))
                    prev = day
            data = pd.DataFrame(rows, columns=["day", "team", "pct", "stretch"])
            # Matchdays: a faint line on each one's middle date, labelled every 5,
            # and a shaded stretch, named by its reason, where 10 days or more
            # pass without a league game
            first_day, last_day = data["day"].min(), data["day"].max()
            matchdays = sorted((d, md) for md, d in load_matchday_dates(league, data_version).items()
                               if first_day <= d <= last_day)
            near_end = last_day - (last_day - first_day) * 0.04
            md_marks = alt.Data(values=[
                {"day": f"{d:%Y-%m-%d}T12:00:00", "label": f'{t("md_short")} {md}' if md % 5 == 0 and d <= near_end else ""}
                for d, md in matchdays
            ])
            md_marks_end = alt.Data(values=[
                {"day": f"{d:%Y-%m-%d}T12:00:00", "label": f'{t("md_short")} {md}'}
                for d, md in matchdays if md % 5 == 0 and d > near_end
            ])
            # Breaks come from the actual game days, not the matchdays' middle dates
            # (rearranged games spread a matchday out), leaving out catch-up games
            game_days = sorted(d for d in load_match_days(league, data_version, rounds_only=True) if first_day <= d <= last_day)
            breaks = alt.Data(values=[
                {"start": f"{a + pd.Timedelta(days=1):%Y-%m-%d}T00:00:00", "end": f"{b:%Y-%m-%d}T00:00:00",
                 "mid": f"{a + (b - a) / 2:%Y-%m-%d}T12:00:00", "label": break_reason(a, b, league)}
                for a, b in zip(game_days, game_days[1:]) if (b - a).days >= 10
            ])
            # Plain values: the chart is drawn in the browser (see below), so the
            # data goes straight into the chart spec. Noon local time keeps each
            # run on its own day in every time zone.
            data = alt.Data(values=[
                {"day": f"{d:%Y-%m-%d}T12:00:00", "team": short_name(team), "share": round(p / 100, 4), "stretch": int(k)}
                for d, team, p, k in zip(data["day"], data["team"], data["pct"], data["stretch"])
            ])
            date_format = "%-d %b" if st.session_state.lang == "en" else "%d/%m"
            def build_chart(colors):
                hover = alt.selection_point(fields=["day"], nearest=True, on="pointerover", clear="pointerout", empty=False)
                base = alt.Chart(data).encode(
                    x=alt.X("day:T", title=None, axis=alt.Axis(format=date_format, labelAngle=0, grid=False)),
                    y=alt.Y("share:Q", title=None, scale=alt.Scale(domain=[0, top / 100], clamp=True),
                            axis=alt.Axis(format=".0%", tickCount=5)),
                    color=alt.Color("team:N", scale=alt.Scale(domain=[short_name(x) for x in teams], range=colors),
                                    legend=alt.Legend(orient="bottom", title=None, symbolType="stroke", symbolStrokeWidth=3,
                                                      columnPadding=22, labelFontSize=12)),
                )
                # Pointing at a line highlights that team: the other lines fade, and its
                # name and latest chance appear at the end of the line. A wide, invisible
                # copy of each line makes the lines easy to hit. Anywhere else, one
                # tooltip per day lists every selected team (dots, brackets and quotes in names
                # are escaped for Vega).
                pick = alt.selection_point(fields=["team"], clear="pointerout",
                                          on="pointerover[event.item && event.item.mark.marktype === 'line']")
                escape = lambda name: re.sub(r"([.\[\]\\'\"])", r"\\\1", name)
                chart = alt.layer(
                    alt.Chart(breaks).mark_rect(opacity=0.06, color="#888888").encode(x="start:T", x2="end:T"),
                    alt.Chart(breaks).mark_text(baseline="top", dy=16, fontSize=11, opacity=0.65)
                        .encode(x="mid:T", y=alt.value(0), text="label:N"),
                    alt.Chart(md_marks).mark_rule(opacity=0.14, strokeWidth=1).encode(x="day:T"),
                    alt.Chart(md_marks).mark_text(align="left", baseline="top", dx=3, dy=2, fontSize=11, opacity=0.65)
                        .encode(x="day:T", y=alt.value(0), text="label:N"),
                    alt.Chart(md_marks_end).mark_text(align="right", baseline="top", dx=-3, dy=2, fontSize=11, opacity=0.65)
                        .encode(x="day:T", y=alt.value(0), text="label:N"),
                    base.mark_line(strokeWidth=2.5, interpolate="monotone").encode(
                        detail="stretch:N", opacity=alt.condition(pick, alt.value(1), alt.value(0.15))),
                    base.mark_circle(size=60).encode(opacity=alt.condition(hover, alt.value(1), alt.value(0))),
                    alt.Chart(data).transform_pivot("team", value="share", groupby=["day"]).mark_rule(strokeDash=[4, 4]).encode(
                        x="day:T",
                        opacity=alt.condition(hover, alt.value(0.5), alt.value(0)),
                        tooltip=[alt.Tooltip("day:T", title=t("trend_date"), format=date_format)]
                                + [alt.Tooltip(f"{escape(team)}:Q", title=team, format=".1%") for team in map(short_name, teams)],
                    ).add_params(hover),
                    base.transform_filter({"param": pick.name, "empty": False})
                        .transform_window(latest="rank()", sort=[alt.SortField("day", order="descending")], groupby=["team"])
                        .transform_filter("datum.latest == 1")
                        .transform_calculate(label="datum.team + '  ' + format(datum.share, '.1%')")
                        .mark_text(align="right", dx=-4, dy=-12, fontSize=13, fontWeight="bold")
                        .encode(text="label:N"),
                    base.mark_line(strokeWidth=14, strokeOpacity=0.001, interpolate="monotone").encode(
                        detail="stretch:N", tooltip=[alt.Tooltip("team:N", title=t("trend_team"))]).add_params(pick),
                ).properties(width="container", height=340, padding={"left": 6, "right": 24, "top": 8, "bottom": 4})
                return chart
            st_components.html(trend_chart_html(build_chart(team_line_colors(teams, dark=False)),
                                                build_chart(team_line_colors(teams, dark=True))), height=440)

# -------------------------------
# -------------------------------
# 1️⃣4️⃣ METHODOLOGY
st.markdown(f"""
<div class="methodology-band">
<div class="methodology-inner">
<h2 class="methodology-heading">{t("methodology_title")}</h2>
<p class="methodology-intro-text">{t("methodology_intro")}</p>
<div class="method-flow">
<div class="flow-step" tabindex="0"><span class="flow-num">1</span><span class="flow-title">{t("step1_title").rstrip(" :")}</span><span class="flow-tip">{t("step1_desc")}</span></div>
<div class="flow-step" tabindex="0"><span class="flow-num">2</span><span class="flow-title">{t("step2_title").rstrip(" :")}</span><span class="flow-tip">{t("step2_desc")}</span></div>
<div class="flow-step" tabindex="0"><span class="flow-num">3</span><span class="flow-title">{t("step3_title").rstrip(" :")}</span><span class="flow-tip">{t("step3_desc")}</span></div>
<div class="flow-step" tabindex="0"><span class="flow-num">4</span><span class="flow-title">{t("step4_title").rstrip(" :")}</span><span class="flow-tip">{t("step4_desc")}</span></div>
<div class="flow-step" tabindex="0"><span class="flow-num">5</span><span class="flow-title">{t("step_home_title").rstrip(" :")}</span><span class="flow-tip">{t("step_home_desc")}</span></div>
<div class="flow-step" tabindex="0"><span class="flow-num">6</span><span class="flow-title">{t("step5_title").rstrip(" :")}</span><span class="flow-tip">{t("step5_desc")}</span></div>
<div class="flow-step" tabindex="0"><span class="flow-num">7</span><span class="flow-title">{t("step6_title").rstrip(" :")}</span><span class="flow-tip">{t("step6_desc")}</span></div>
<div class="flow-step" tabindex="0"><span class="flow-num">8</span><span class="flow-title">{t("step7_title").rstrip(" :")}</span><span class="flow-tip">{t("step7_desc")}</span></div>
</div>
</div>
</div>
""", unsafe_allow_html=True)


# -------------------------------
# 14️⃣ BOTTOM ABOUT ME

st.markdown(f"""
<div id="about-me" class="about-band">
<div class="about-band-inner">
<h2 class="about-heading">{t("about_title")}</h2>
<p>{t("about_p1")}</p>
<p>{t("about_p2")}</p>
<p>{t("about_p3")}</p>
<p class="about-cta-text">{t("about_cta")}</p>
<div class="icon-row">
<a href="https://www.linkedin.com/in/victoria-friss-de-kereki/" target="_blank" class="icon-chip" aria-label="LinkedIn"><svg viewBox="0 0 24 24" width="19" height="19" fill="currentColor" aria-hidden="true"><path d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433c-1.144 0-2.063-.926-2.063-2.065 0-1.138.92-2.063 2.063-2.063 1.14 0 2.064.925 2.064 2.063 0 1.139-.925 2.065-2.064 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z"/></svg></a>
<a href="https://medium.com/@vickyfrissdekereki" target="_blank" class="icon-chip" aria-label="Medium"><svg viewBox="0 0 24 24" width="19" height="19" fill="currentColor" aria-hidden="true"><path d="M13.54 12a6.8 6.8 0 01-6.77 6.82A6.8 6.8 0 010 12a6.8 6.8 0 016.77-6.82A6.8 6.8 0 0113.54 12zM20.96 12c0 3.54-1.51 6.42-3.38 6.42-1.87 0-3.39-2.88-3.39-6.42s1.52-6.42 3.39-6.42 3.38 2.88 3.38 6.42M24 12c0 3.17-.53 5.75-1.19 5.75-.66 0-1.19-2.58-1.19-5.75s.53-5.75 1.19-5.75C23.47 6.25 24 8.83 24 12z"/></svg></a>
<a href="https://github.com/vickyfriss" target="_blank" class="icon-chip" aria-label="GitHub"><svg viewBox="0 0 24 24" width="19" height="19" fill="currentColor" aria-hidden="true"><path d="M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373-12-12-12"/></svg></a>
<a href="mailto:vicky_friss@hotmail.com" class="icon-chip" aria-label="Email"><svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3.5 6.5 12 13l8.5-6.5"/></svg></a>
</div>
</div>
</div>
""", unsafe_allow_html=True)

# -------------------------------
# 15️⃣ FOOTER
st.markdown(f"""
<div style="text-align:center; padding:10px 0 30px 0; font-size:13px; color:#999;">
    {t("footer")}
</div>
""", unsafe_allow_html=True)