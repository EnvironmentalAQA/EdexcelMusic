"""Fuller exam-focused notes for every 9MU0 topic: what the mark schemes reward, vocabulary to use, how to plan the essays,
links to wider listening, and where marks are lost.  These extend notes_music.py (build.py appends sections, keys and mistakes)."""
from gen.model import Note


def N(topic, sections, keys=(), mistakes=()):
    return Note(topic, sections, keys=list(keys), mistakes=list(mistakes))


LISTEN = ("Scoring in the listening questions", [
    "Answers are point marked: one precise word or phrase per mark. ‘Imitation between violin and cello’ scores; ‘the instruments copy each other’ may not.",
    "Use bar numbers or timings from the skeleton score where they are given, and name the exact instrument or device.",
    "‘Describe’ questions with 3 marks want three separate features – a list of precise terms is fine."])
ESSAY = ("Planning the Question 6 essay (30 marks)", [
    "The top level needs an evaluative argument: say how and why the composer’s choices work, not just what they are.",
    "Cover each element named in the question with several precise examples (bar, timing, section).",
    "Link to context (date, genre, purpose, composer’s influences) and to at least two other relevant works – set works or wider listening – to justify points.",
    "Finish with a judgement that answers the question directly."])


def SW(topic, focus, vocab, wider, mistakes):
    return N(topic, [LISTEN, ESSAY, ("What to know in detail", focus), ("Wider listening links", wider)], vocab, mistakes)


NOTES = [
    SW("bach-ein-feste-burg",
       ["Movement 1: a chorale fantasia/fugue built on the Lutheran chorale, with the chorale melody in canon between the highest and lowest parts.",
        "Movement 2: soprano and bass duet – the bass sings florid lines while the soprano sings the decorated chorale.",
        "Movement 8: plain four-part chorale harmonisation; know perfect, imperfect and interrupted cadences and the use of passing notes and suspensions.",
        "Context: written for the Reformation festival in Leipzig; Lutheran worship; Baroque forces (strings, oboes, continuo)."],
       [("Chorale", "A Lutheran hymn tune"), ("Ritornello", "A recurring instrumental passage"), ("Basso continuo", "Bass line with chords, played by cello/organ/harpsichord")],
       ["Other Bach cantatas (e.g. BWV 140 ‘Wachet auf’).", "Handel’s Messiah choruses for contrapuntal choral writing.", "Purcell or Buxtehude for earlier Baroque vocal music."],
       ["Calling the whole cantata ‘fugal’.", "Not naming specific cadence types in Movement 8."]),
    SW("vaughan-williams",
       ["A song cycle for tenor, piano and string quartet setting poems from Housman’s A Shropshire Lad (1909).",
        "Modal harmony, parallel chords and folk-song influence; word painting such as wind in No. 1.",
        "‘Is my team ploughing?’: dialogue between the dead man and his living friend, set with contrasting textures.",
        "‘Bredon Hill’: bell imitations and static chords."],
       [("Song cycle", "A group of songs linked by text or theme"), ("Modal", "Based on modes rather than major/minor keys"), ("Word painting", "Music that imitates the meaning of words")],
       ["Schubert, Winterreise or Erlkönig.", "Butterworth, A Shropshire Lad songs.", "Britten, Serenade for Tenor, Horn and Strings."],
       ["Saying the cycle is for voice and piano only.", "Missing examples of word painting."]),
    N("vocal-wider", [("Using wider listening for marks", [
        "Wider listening is credited when it supports a point – name the piece, composer and the feature that links it to the question.",
        "Pick works from different periods: Baroque (Bach, Handel), Romantic song (Schubert, Schumann), 20th-century English song (Butterworth, Britten).",
        "Prepare two or three precise features for each wider work, not just its title."])],
      [("Lied", "German Romantic art song")], ["Name-dropping works with no musical detail."]),
    SW("wieck-schumann",
       ["Piano Trio in G minor, Op. 17 (1846), first movement in sonata form.",
        "Lyrical first subject in G minor; second subject in the relative major (B flat); development with fugal/imitative passages.",
        "Balanced writing for piano, violin and cello; piano often leads with full textures.",
        "Context: early Romantic chamber music; Clara’s career as a pianist and composer in a male-dominated world."],
       [("Sonata form", "Exposition, development, recapitulation"), ("Relative major", "Major key sharing the key signature of a minor key")],
       ["Robert Schumann, Piano Quintet.", "Mendelssohn, Piano Trio No. 1 in D minor.", "Fanny Mendelssohn, Piano Trio."],
       ["Wrong key for the second subject.", "Describing texture without naming which instrument leads."]),
    SW("berlioz",
       ["Symphonie fantastique (1830), first movement ‘Rêveries – Passions’: programmatic, built on the idée fixe.",
        "Slow introduction followed by an Allegro in a modified sonata form.",
        "Large Romantic orchestra; innovative orchestration (divided strings, wind colour).",
        "Context: programme music depicting an artist’s obsession with his beloved."],
       [("Idée fixe", "A recurring melody representing the beloved"), ("Programme music", "Instrumental music that tells a story or depicts a scene")],
       ["Liszt symphonic poems.", "Wagner leitmotifs.", "Strauss tone poems (Don Juan)."],
       ["Calling the idée fixe a leitmotif without explanation.", "Ignoring the programme."]),
    N("instrumental-wider", [("Using wider listening for marks", [
        "Choose chamber and orchestral works that share a feature with the set works: sonata form, Romantic harmony, programme.",
        "Examples: Mendelssohn, Brahms, Liszt, Dvořák.", "Give one precise feature per work."])],
      [("Chamber music", "Music for a small group of players")], ["Wider works with no link to the question."]),
    SW("elfman",
       ["Batman Returns (1992, dir. Tim Burton): large orchestra with choir, celesta and synthesiser.",
        "Leitmotifs for Batman, the Penguin and Catwoman; dark gothic harmony with chromaticism.",
        "Fairy-tale sonorities (celesta, harp, choir) contrast with brass fanfares.",
        "Context: late 20th-century Hollywood orchestral scoring influenced by Herrmann."],
       [("Leitmotif", "A musical idea linked to a character"), ("Mickey-mousing", "Music matching on-screen action exactly")],
       ["Elfman, Edward Scissorhands.", "John Williams, Star Wars.", "Herrmann, Vertigo."],
       ["Describing the film instead of the music.", "No named instruments."]),
    SW("herrmann",
       ["Psycho (1960, dir. Alfred Hitchcock): string orchestra only – ‘black and white’ sound.",
        "Prelude: ostinati, dissonant chords (the ‘Psycho chord’), driving rhythms.",
        "The Murder: screeching violin glissandi and repeated dissonances.",
        "Context: Hitchcock–Herrmann partnership; suspense through restricted timbre."],
       [("Ostinato", "A repeated musical pattern"), ("Glissando", "A slide between notes")],
       ["Herrmann, Vertigo.", "John Williams, Jaws.", "Shostakovich string quartets for intense string writing."],
       ["Saying the score uses brass or percussion.", "No mention of the limited forces."]),
    N("film-wider", [("Using wider listening for marks", [
        "Compare techniques: leitmotif, ostinato, orchestration for mood, diegetic vs non-diegetic music.",
        "Examples: John Williams, Hans Zimmer, Ennio Morricone, Howard Shore.", "Name the cue and the effect."])],
      [("Diegetic music", "Music the characters can hear")], ["Listing composers only."]),
    SW("kate-bush",
       ["Hounds of Love (1985): ‘Hounds of Love’, ‘Cloudbusting’, ‘And Dream of Sheep’, ‘Under Ice’.",
        "Fairlight CMI synthesiser and sampling; layered vocals; unusual structures.",
        "‘Cloudbusting’: driving string ostinato and building texture.",
        "Context: 1980s art pop; production technology."],
       [("Sampling", "Recording and reusing sounds"), ("Fairlight CMI", "An early digital sampling synthesiser")],
       ["Peter Gabriel, So.", "Björk, Homogenic.", "Pink Floyd, The Dark Side of the Moon."],
       ["Vague ‘synth’ descriptions.", "No reference to production."]),
    SW("beatles",
       ["Revolver (1966): ‘Eleanor Rigby’ (string octet), ‘Here, There and Everywhere’, ‘I Want to Tell You’, ‘Tomorrow Never Knows’.",
        "Studio experimentation: tape loops, ADT, reversed sounds.",
        "Indian influence (drone, sitar) in ‘Tomorrow Never Knows’.",
        "Context: mid-1960s move from live band to studio art."],
       [("Tape loop", "A recorded segment played repeatedly"), ("ADT", "Artificial double tracking")],
       ["The Beach Boys, Pet Sounds.", "The Beatles, Sgt. Pepper.", "Pink Floyd, Piper at the Gates of Dawn."],
       ["Confusing songs.", "No studio techniques."]),
    N("popular-wider", [("Using wider listening for marks", [
        "Use albums that show production innovation, structure or fusion.", "Examples: Pet Sounds, Sgt. Pepper, Peter Gabriel, Radiohead.", "Link specific tracks to the question."])],
      [("Concept album", "An album unified by theme")], ["No specific tracks."]),
    SW("debussy",
       ["Estampes (1903): ‘Pagodes’ (Javanese gamelan influence), ‘La soirée dans Grenade’ (Spanish habanera rhythm).",
        "Pentatonic and whole-tone scales; parallel chords; layered textures.",
        "Impressionism: colour and atmosphere rather than development.",
        "Context: Paris 1889 Exposition and gamelan."],
       [("Pentatonic", "A five-note scale"), ("Habanera", "A Cuban dance rhythm")],
       ["Ravel, Rapsodie espagnole.", "Debussy, Prélude à l’après-midi d’un faune.", "Colin McPhee, Tabuh-Tabuhan."],
       ["Calling Debussy Romantic.", "No named scales."]),
    SW("shankar",
       ["Breathing Under Water (2007): Anoushka Shankar with Karsh Kale – sitar with electronica.",
        "Raga-based melody, tabla, drones combined with beats and Western harmony.",
        "‘Burn’, ‘Breathing Under Water’, ‘Easy’.",
        "Context: 21st-century fusion of Indian classical and Western popular styles."],
       [("Raga", "Indian melodic framework"), ("Tala", "Indian rhythmic cycle")],
       ["Ravi Shankar, collaborations with Philip Glass (Passages).", "Talvin Singh, OK.", "Nitin Sawhney, Beyond Skin."],
       ["Mixing up raga and tala.", "No electronic features."]),
    N("fusions-wider", [("Using wider listening for marks", [
        "Choose works that fuse traditions: Debussy and gamelan, Ravi Shankar and Philip Glass, Afro-Cuban jazz.", "Explain which elements come from each tradition.", "Be precise."])],
      [("Fusion", "Combining musical traditions")], ["Vague links."]),
    SW("saariaho",
       ["Petals (1988) for cello and live electronics: extended techniques, harmonics, sul ponticello, multiphonics.",
        "Electronics: reverb, harmoniser; timbre as structure.",
        "Free tempo and rhythm; contrasting fragile and violent material.",
        "Context: spectralism and IRCAM."],
       [("Extended techniques", "Unconventional ways of playing"), ("Sul ponticello", "Bowing near the bridge for a glassy sound")],
       ["Saariaho, Lichtbogen.", "Grisey, Partiels.", "Berio, Sequenza."],
       ["No extended techniques named.", "Ignoring the electronics."]),
    SW("stravinsky",
       ["The Rite of Spring (1913): Introduction, ‘The Augurs of Spring’, ‘Ritual of Abduction’.",
        "Polyrhythm, irregular accents, ostinato, bitonality (the ‘Augurs’ chord).",
        "Huge orchestra; high bassoon solo opening.",
        "Context: Ballets Russes premiere riot in Paris."],
       [("Bitonality", "Two keys at once"), ("Polyrhythm", "Several rhythms at once")],
       ["Stravinsky, Petrushka.", "Bartók, Allegro barbaro.", "Varèse, Ionisation."],
       ["Vague ‘rhythmic’ descriptions.", "No harmony detail."]),
    N("new-directions-wider", [("Using wider listening for marks", [
        "Choose 20th- and 21st-century works using new techniques: Cage, Reich, Varèse, Ligeti.", "Explain the technique.", "Be precise."])],
      [("Minimalism", "Music built from repeated small patterns")], ["No technique named."]),
    N("elements", [("Using the elements for marks", [
        "Organise answers by element: melody, harmony, tonality, structure, sonority, texture, tempo/metre/rhythm.",
        "Use precise vocabulary for each.", "Listen for one element at a time in practice."])],
      [("Tonality", "Key and its relationships")], ["Mixing elements."]),
    N("dictation", [("Scoring in dictation", [
        "One mark per correct pitch and rhythm; check the key signature and bar totals.", "Sing the interval from the previous note.", "Fill in rhythms first, then pitches."])],
      [("Interval", "Distance between two notes")], ["Bars not adding up."]),
    N("comparison", [("Question 5 technique", [
        "Compare the unfamiliar piece with a set work on the elements the question names.", "Give similarities and differences with examples from both.", "Conclude with a judgement."])],
      [("Comparison", "Discussing similarities and differences")], ["Only describing the unfamiliar piece."]),
    N("performing", [("Component 1 tips", [
        "Choose pieces at or above grade 7 difficulty for full credit, or accept scaling.", "Accuracy, fluency, expression and technical control are assessed.", "Record in good conditions."])],
      [("Recital", "A performance of several pieces")], ["Choosing pieces too hard to play well."]),
    N("composing", [("Component 2 tips", [
        "Develop ideas rather than repeat them.", "Show control of structure and texture.", "Annotate the score or recording with intentions."])],
      [("Development", "Changing a musical idea")], ["Static ideas."]),
    N("technique", [("Compositional technique", [
        "Bach chorale harmonisation: correct cadences, voice-leading, no parallel fifths or octaves.", "Two-part counterpoint rules.", "Practise regularly."])],
      [("Parallel fifths", "Two voices moving in perfect fifths – avoided")], ["Parallel fifths and octaves."]),
]
