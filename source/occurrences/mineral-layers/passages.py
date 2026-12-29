"""Passage-level readings for the pinned MRDS archives. No map votes."""
from collections import defaultdict
import re

WORK, MINE, DISTRICT, REGION, UNKNOWN = 'Specimen / working', 'Mine', 'District', 'Region', 'Unresolved'
SHARED, TRACED = 'Shared or inherited description', 'Traced observation'
LG = 'https://pubs.usgs.gov/of/1999/0574/report.pdf#page='
NM = 'https://pubs.usgs.gov/of/2002/0113/ofr20020113.pdf#page='
LINCOLN = 'https://www.canadianminingreport.com/company_resource/150724_NI43-101_Sutte_Lin_F.pdf#page='
REVIEWS = {}


def review(ids, terms, scale, subject, reason, *sources, inherited='', block=False, peer=None):
    for code in ids.split():
        for name in terms.split():
            REVIEWS[code, name.lower()] = dict(scope=scale, subject=subject, reason=reason, sources=sources,
                                                inherited=inherited, block=block, peer=peer)


# No recognized heading precedes these mentions. Interpret the subject in
# context. A location in this register never confirms a mineral identification.
review('10002947', 'Boulangerite', WORK, 'Marble boulders on a Chatham Creek dump',
       'Placer workings exposed loose float. Its bedrock source is unknown.', ('LG128 · p. 279', LG+'279'))
review('10002953', 'Boulangerite Jamesonite', WORK, 'Shear 600 ft from Homestake adit portal',
       'The preceding passage locates the shear. Freeman offers alternative readings of a historical identification.',
       ('LG157 · p. 349', LG+'349'))
review('10007609', 'Talc', MINE, 'Diamond Creek footwall',
       'The contrast with the hanging wall suggests mine geology. Talc occurs in a schist name.')
review('10018352', 'Microcline', MINE, 'Silver Rocker pegmatite',
       'The mineral list follows a description of narrow outcrops. Which outcrop supplied the material is unclear.')
review('10019052 10094776', 'Ankerite', MINE, 'Atlas property near Mullan',
       'The named veins belong to Atlas. A possible fault connection links the host record to that property.',
       inherited='Silver Strand and Agnes describe the same comparison with Atlas.', block=True)
review('10020017', 'Andradite', UNKNOWN, 'Gangue list',
       'A bare list has no locality, sample or working in its wording.')
review('10026281', 'Muscovite', MINE, 'Peachbottom mineralized zone',
       'The account follows the schists, ore textures and molybdenite through a deposit. Several mentions name host rocks.')
review('10028769', 'Talc', MINE, 'Schist beside the Thorpe vein zone',
       'The description places schist next to several veins. It does not identify talc as ore.')
review('10037234', 'Plumbojarosite', MINE, 'Rose breccia zone',
       'Two groups of workings explore the same altered breccia. A particular exposure is unspecified.')
review('10040655', 'Ankerite', WORK, 'Footwall vein at the 300 ft level',
       'Knopf describes quartz and ankerite in a second vein 12 ft into the footwall of the Norwegian vein.',
       ('Knopf (1929) · printed p. 77', 'https://pubs.usgs.gov/pp/0157/report.pdf#page=95'))
review('10042802', 'Muscovite', UNKNOWN, 'Quartzite and alteration descriptions',
       'A lithology and a structures entry using the word “local” give no named working or sample.')
review('10046767', 'Orthoclase', UNKNOWN, 'Alaskite texture',
       'Grain texture suggests examined material. The location of the material is unspecified.')
review('10055688', 'Microcline', MINE, 'Etta pegmatite core',
       'Core describes a pegmatite zone. The specimen remark refers to other minerals.')
review('10067300 10088538', 'Gypsum', DISTRICT, 'Austinville–Ivanhoe mineralization',
       'The same numbered account of late minerals spans both records and cites multiple studies. District scope is provisional.',
       inherited='The vug and vein sequence is shared by Ivanhoe and Austinville East.')
review('10067854', 'Muscovite', MINE, 'Calera ore bodies',
       'The gangue list sits between descriptions of ore-bearing shears and ore-body geometry.')
review('10068090 10068093 10068095', 'Sillimanite', REGION, 'Inwood metamorphic grade',
       'Regional metamorphism reached a named grade. A grade name alone cannot establish a quarry specimen.',
       inherited='Three Inwood entries repeat the grade and metamorphic sequence.', block=True)
review('10068120', 'Zircon', UNKNOWN, 'Accessory mineral list',
       'The list follows a metamorphic history with no named exposure or specimen.')
review('10068184 10068199', 'Zircon', REGION, 'Wepawaug metasedimentary rocks',
       'The shared list follows a description of the rock unit. Regional scope is provisional.',
       inherited='The same accessory list follows nearly identical unit descriptions at two quarries.')
review('10097560', 'Boulangerite', WORK, 'Wackwitz metallurgical material',
       'The metallic phase list follows the account of a 1983 sample. The precise specimen link is uncertain.',
       ('LG090 · p. 186', LG+'186'))
review('10097560', 'Jamesonite', WORK, 'Wackwitz mineralized horizon',
       'The description distinguishes examined sections from a later metallic phase list.',
       ('LG090 · p. 186', LG+'186'))
review('10102142', 'Orthoclase', MINE, 'Cyclone granite porphyry dike',
       'The account gives a specific dike orientation and rock texture. The exact exposure is unclear.')
review('10107507', 'Muscovite', UNKNOWN, 'Rock type 3 in an older entry',
       'The record explicitly credits a deleted entry. The schist name has no secure exposure here.',
       inherited='MRDS attributes this text to deleted record 10263998. The original passage is unavailable.')
review('10108391', 'Microcline', MINE, 'Jacobsen Ranch pegmatite dike',
       'The note names the dike and places microcline in its outer zones. Its relationship to Shaffer Hill is unresolved.', block=True)
review('10150868', 'Muscovite', MINE, 'Ore Knob host rocks',
       'The passage distinguishes host rocks from nearby schists and from sulfide bodies.')
review('10173000', 'Rhodonite', UNKNOWN, 'Butte gangue inventory',
       'The record spans multiple workings. Its ordered gangue list gives no specific spatial extent.')
review('10202645', 'Staurolite', MINE, 'Calloway wall rocks',
       'The assemblage is beside biotite-sericite schist. The entry gives no level or sample.')
review('10307737', 'Boulangerite Jamesonite', WORK, 'Bellows Creek dozer trench',
       'LG148 describes a shear exposed in 1983. The account cites an oral communication. The identification method is unspecified.',
       ('LG148 · p. 325', LG+'325'))
review('10307957', 'Ankerite Pyrrhotite', MINE, 'Divide prospect (NM058), comparison for Divide Hill',
       'NM118 predicts mineralization by analogy to Divide. The accompanying vein and ore descriptions closely follow NM058. Attribution to Divide Hill remains uncertain.',
       ('Divide Hill · NM118', NM+'293'), ('Divide · NM058', NM+'158'), ('Divide veins · p. 159', NM+'159'),
       inherited='The author explicitly names the neighboring prospect as the basis for the expectation.', block=True, peer='10308665')
review('10308009', 'Ankerite', WORK, 'Center Creek Beach pit bedrock',
       'The veins occur in bedrock exposed in the pit. This does not establish the mineral in placer concentrate.',
       ('NM286 · p. 672', NM+'672'))
review('10308942', 'Ankerite', UNKNOWN, 'Marble along lower Boulder Creek',
       'The note locates bedrock along a reach of the creek. A connection to a specific placer working or lode is unclear.',
       ('NM168 · p. 403', NM+'403'))
review('10309036', 'Boulangerite Jamesonite', WORK, 'Wyoming shear zone',
       'The passage allows either or both minerals. Nearby samples came from exposures and dumps, with no unique sample assignment.',
       ('LG118 · p. 253', LG+'253'))
review('10310593 10310669', 'Ankerite Talc', REGION, 'Mother Lode belt',
       'The surrounding account generalizes about Mother Lode veins and alteration before turning to local geology.',
       inherited='Related Mother Lode descriptions recur at Bonanza and Pocket Belt.')
review('10310611', 'Talc', REGION, 'Mother Lode belt',
       'The vein description names the Mother Lode type and precedes the local section.',
       inherited='The mineral sequence matches the regional passages at Bonanza and Pocket Belt.')
review('10310683', 'Pyrrhotite', REGION, 'East Belt deposits',
       'The passage compares ore deposits of two belts and generalizes about associated sulfides.')

# The following readings are limited to the reviewed record, mineral and section.
# The heading is evidence for editorial placement, never a default scope rule.
BELT = {
    'ankerite': '10310583 10310585 10310589 10310594 10310599 10310615 10310625 10310633 10310634 10310635 10310659 10310660 10310663 10310668 10310684 10310688 10310692'.split(),
    'talc': '10310598 10310625'.split(),
    'pyrrhotite': '10310586 10310627 10310653 10310704 10310714 10310715'.split(),
}
LOCAL = {
    ('10310692', 'ankerite'): (UNKNOWN, 'Shear zones on the consolidated property',
        'Both records date the merger to 1906. Wildman Geology 3 describes a single vein system with Lincoln. The original sentence could concern one working or the whole system.'),
    ('10310599', 'ankerite'): (MINE, 'Central Eureka and Old Eureka together',
        'The sentence explicitly covers both mines. It cannot assign the rock to only one.'),
    ('10310589', 'ankerite'): (MINE, 'Big Canyon breccia matrix',
        'The matrix is distinguished from the basaltic wall-rock fragments. No individual sample is identified.'),
    ('10310663', 'ankerite'): (WORK, 'Pacific vein at 1,600 ft',
        'The preceding sentence identifies the Pacific vein. This account cites Logan (1934). The original attribution has not been independently checked.'),
    ('10310598', 'talc'): (MINE, 'Carson Hill vein systems',
        'The text distinguishes Calaveras schist from altered rock southwest of the Bull vein. Talc-carbonate names a rock type.'),
}

def interpret(code, key, heading, ordinal, text):
    result = dict(scope=UNKNOWN, subject='Place not established', reason='No reading for this passage yet.',
                  sources=[], inherited='', block=False, peer=None, reviewed=False, traced='')
    if not heading and (code, key) in REVIEWS:
        result.update(REVIEWS[code, key], reviewed=True)
        if code == '10097560' and key == 'jamesonite':
            if ordinal <= 2 and 'polished sections' in text.lower():
                result.update(subject='Polished sections from Wackwitz',
                              reason='The report describes the sections and names jamesonite. The later metallic phase list is a separate account.',
                              traced='Metz and Robinson describe their examination of ten polished sections.',
                              sources=[('Wackwitz · PDF p. 27', 'https://dggs.alaska.gov/webpubs/mirl/of/text/mirl_of80_08.pdf#page=27'),
                                       ('LG090 · p. 186', LG+'186')])
            else:
                result.update(subject='Wackwitz metallic phase list',
                              reason='A later account follows a 1983 metallurgical sample. The specimen attribution is uncertain.')
        if code == '10040655':
            result['traced'] = 'Knopf describes the footwall vein at the same level in Professional Paper 157.'
        if code in ('10019052', '10094776'):
            result['peer'] = '10019052' if code == '10094776' else '10094776'
        if code in ('10068090', '10068093', '10068095'):
            result['peer'] = '10068090' if code == '10068095' else '10068095'
    elif heading.upper().startswith('REGIONAL') and code in BELT.get(key, ()):
        result.update(scope=REGION, reviewed=True,
                      subject='East Belt deposits' if key == 'pyrrhotite' else 'Mother Lode belt',
                      reason='The surrounding passage generalizes about belt mineralization and host rocks. Individual occurrences need separate evidence.')
    elif heading.upper().startswith('LOCAL') and (code, key) in LOCAL:
        scope, subject, reason = LOCAL[code, key]
        result.update(scope=scope, subject=subject, reason=reason, reviewed=True)
        if code == '10310692':
            result.update(peer='10310639', block=True,
                          inherited='Both entries list C. Downey in March 2006. Lincoln Geology 4 ends a longer account with Hazlitt and Russell (1990). Wildman cites them elsewhere. The 1990 text and direction of reuse remain unverified.',
                          sources=[('Lincoln record · consolidation and wording', 'https://westernmininghistory.com/mine-detail/10310639/'),
                                   ('2015 report · property history', LINCOLN+'58'),
                                   ('2015 report · similar alteration', LINCOLN+'78'),
                                   ('1990 field guide · GSN SP-11 listing', 'https://www.gsnv.org/wp-content/uploads/GSN-Publications-List.pdf#page=1')])
    return result


def index_passages(lines, hits, labels):
    """Link matching sentences against listed and unlisted network records.

    Preserve numbered field order. Only explicit section headings change the
    carried heading and the state is reset between records. A paragraph can
    contain multiple accounts of the same mineral, so retain each occurrence.
    """
    terms = {k for by_name in hits.values() for k, entries in by_name.items()
             if any(entry[0] == 'Geology' for entry in entries)}
    by_word = {k: re.compile(r'(?<!\w)'+re.escape(k)+r'(?!\w)', re.I) for k in terms}
    peers, same_line = defaultdict(dict), defaultdict(dict)
    passages = defaultdict(lambda: defaultdict(list))
    for code, rows in lines.items():
        heading = ''
        for number, raw, names in sorted(rows, key=lambda row: int(row[0])):
            counts = defaultdict(int)
            for paragraph in raw.replace('\\n', '\n').splitlines():
                text = ' '.join(paragraph.split())
                if re.fullmatch(r'(?:LOCAL|REGIONAL) GEOLOGY(?: \(CONTINUED\))?:?', text, re.I):
                    heading = text
                for key in sorted(names & terms):
                    for match in by_word[key].finditer(text):
                        counts[key] += 1
                        i, j = match.span()
                        snippet = ('…' if i > 115 else '') + text[max(0, i-115):j+97] + ('…' if j+97 < len(text) else '')
                        # Require the complete sentence, not a short phrase.
                        before = re.split(r'(?<=[.!?]) +', text[:i])[-1]
                        after = re.split(r'(?<=[.!?]) +', text[j:])[0]
                        sentence = (before + text[i:j] + after).casefold()
                        token = (key, sentence) if len(sentence.split()) >= 9 else None
                        line = (key, raw)
                        ref = [code, labels[code], number, heading, snippet]
                        if token:
                            peers[token].setdefault(code, ref)
                        same_line[line].setdefault(code, ref)
                        if key in hits.get(code, {}):
                            item = interpret(code, key, heading, counts[key], text)
                            item.update(heading=heading, line=number, occurrence=counts[key], excerpt=snippet)
                            passages[code][key].append((item, token, line))
    output = {}
    for code, records in passages.items():
        output[code] = {}
        for key, matches in records.items():
            entries = output[code][key] = []
            for item, token, line in matches:
                related = {}
                for kind, index in [('Matching sentence', peers.get(token, {})), ('Identical comment', same_line[line])]:
                    for target, ref in index.items():
                        if target != code:
                            related.setdefault(target, [kind, *ref])
                peer = item.pop('peer')
                if peer and peer not in related:
                    # Hand-checked near matches and comparisons, never inferred
                    # from shared place names or a common reporter.
                    snippets = [ref for (mineral, _), group in same_line.items()
                                if mineral == key and (ref := group.get(peer))]
                    if snippets:
                        related[peer] = ['Cited comparison' if peer == '10308665' else 'Related wording', *snippets[0]]
                inherited = item.pop('inherited')
                traced = item.pop('traced')
                item['lineage'] = SHARED if related or inherited else TRACED if traced else UNKNOWN
                item['evidence'] = inherited or traced or (
                    'The same text occurs under another record. The underlying observations may differ.' if related else
                    'Observation history unresolved. Distinct wording cannot establish independence.')
                item['related'] = sorted(related.values(), key=lambda x: (x[1] != peer, x[1]))
                entries.append(item)
    return output
