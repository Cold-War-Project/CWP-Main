"""Historical GDP targets for mod tags, from Maddison Project 2023 (via OWID csv, 2011 int$).
1946 value where Maddison has one; otherwise 1950 x BACKCAST (1946 = about 0.88 of 1950 for countries
without a 1946 figure: world growth 1946-50 was about 3-4 % a year outside the war-damaged economies)."""
import csv, os
BACKCAST = 0.88
HERE = os.path.dirname(__file__)
CSV = os.path.join(HERE, 'maddison_2023_gdp_owid.csv')

# mod tag(s) -> Maddison entity list. Only countries whose 1946 territory in the mod is close to the
# Maddison entity are used as benchmarks; empires and split occupation zones are summed.
MAP = {
    ('USA',): ['United States'], ('CAN', 'NEW'): ['Canada'], ('GBR',): ['United Kingdom'], ('FRA',): ['France'],
    ('ITA',): ['Italy'], ('SPA',): ['Spain'], ('POR',): ['Portugal'], ('SWE',): ['Sweden'], ('NOR',): ['Norway'],
    ('DEN',): ['Denmark'], ('FIN',): ['Finland'], ('SWI',): ['Switzerland'], ('BEL',): ['Belgium'], ('IRE',): ['Ireland'],
    ('AUS',): ['Austria'], ('GRE',): ['Greece'], ('TUR',): ['Turkey'], ('HUN',): ['Hungary'], ('ROM',): ['Romania'],
    ('BOZ', 'AOZ', 'FOZ', 'DDR'): ['Germany'], ('RUS',): ['USSR'], ('JAP',): ['Japan'],
    ('HND',): ['India', 'Pakistan', 'Bangladesh'], ('ROC', 'PRC'): ['China'], ('STK', 'NRK'): ['South Korea', 'North Korea'],
    ('ARG',): ['Argentina'], ('BRZ',): ['Brazil'], ('MEX',): ['Mexico'], ('CHL',): ['Chile'], ('CLM',): ['Colombia'],
    ('PEU',): ['Peru'], ('VNZ',): ['Venezuela'], ('URU',): ['Uruguay'], ('CUB',): ['Cuba'], ('BOL',): ['Bolivia'],
    ('ECU',): ['Ecuador'], ('AST',): ['Australia'], ('NZL',): ['New Zealand'], ('SAF',): ['South Africa'],
    ('EGY',): ['Egypt'], ('PHI',): ['Philippines'], ('THA',): ['Thailand'], ('IDS', 'WPP'): ['Indonesia'],
    ('PER', 'AZR'): ['Iran'], ('IRQ',): ['Iraq'], ('SRI',): ['Sri Lanka'], ('MYM',): ['Myanmar'], ('ETH', 'ERI'): ['Ethiopia', 'Eritrea'],
    ('POL',): ['Poland'], ('CZH',): ['Czechoslovakia'], ('YUG',): ['Yugoslavia'], ('BUL',): ['Bulgaria'],
    ('NET',): ['Netherlands'],
}

def load():
    rows = list(csv.DictReader(open(CSV, encoding='utf-8')))
    by = {}
    for r in rows:
        if r['year'] in ('1946', '1950') and r['gdp']:
            by[(r['entity'], r['year'])] = float(r['gdp'])
    out = {}
    for tags, ents in MAP.items():
        tot, src = 0.0, []
        ok = True
        for e in ents:
            if (e, '1946') in by:
                tot += by[(e, '1946')]; src.append(e + ' 1946')
            elif (e, '1950') in by:
                tot += by[(e, '1950')] * BACKCAST; src.append(e + ' 1950x%.2f' % BACKCAST)
            else:
                ok = False; src.append(e + ' MISSING')
        if ok:
            out[tags] = (tot, '; '.join(src))
    return out

if __name__ == '__main__':
    for k, (v, s) in load().items():
        print(k, round(v / 1e9, 1), s)
