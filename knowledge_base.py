"""
ExamMagic AI - Physics 10th Standard Knowledge Base
Complete NCERT/CBSE Physics knowledge for 3 bots.
Each topic has: concept, formulas, examples, key points.
Bots use this to answer WITHOUT needing external API.
"""

PHYSICS_10TH = {
    "Light - Reflection and Refraction": {
        "concepts": [
            {
                "topic": "Reflection of Light",
                "explanation": "When light falls on a polished surface, it bounces back. This is called reflection. Laws: (1) Angle of incidence = Angle of reflection. (2) Incident ray, reflected ray, and normal all lie in the same plane.",
                "formulas": [],
                "key_points": [
                    "Regular reflection: smooth surface (mirror)",
                    "Diffused/irregular reflection: rough surface (wall)",
                    "Image in plane mirror: virtual, erect, same size, laterally inverted",
                ],
            },
            {
                "topic": "Spherical Mirrors",
                "explanation": "Concave mirror: reflecting surface is curved inward (like a spoon). Converges light. Used in torches, headlights, dentist mirrors. Convex mirror: reflecting surface is curved outward. Diverges light. Used in rear-view mirrors of vehicles.",
                "formulas": [
                    "Mirror formula: 1/v + 1/u = 1/f",
                    "Magnification: m = -v/u = h'/h",
                    "Relation: R = 2f (radius of curvature = 2 x focal length)",
                ],
                "key_points": [
                    "Sign convention: All distances measured from pole. Along direction of light = positive.",
                    "Concave: f is negative, Convex: f is positive",
                    "Object at infinity -> image at focus (concave)",
                    "Object between P and F of concave -> virtual, erect, enlarged image",
                    "Convex mirror always gives virtual, erect, diminished image",
                ],
            },
            {
                "topic": "Refraction of Light",
                "explanation": "Bending of light when it passes from one medium to another. Light bends towards normal when going from rarer to denser medium, and away from normal when going from denser to rarer medium.",
                "formulas": [
                    "Snell's Law: n1 * sin(i) = n2 * sin(r)",
                    "Refractive index: n = speed in vacuum / speed in medium = c/v",
                    "n = sin(i) / sin(r)",
                ],
                "key_points": [
                    "Refractive index of water: 1.33",
                    "Refractive index of glass: 1.5",
                    "Refractive index of diamond: 2.42",
                    "Higher refractive index = optically denser = light travels slower",
                ],
            },
            {
                "topic": "Lenses",
                "explanation": "Convex lens (converging): thicker in middle. Forms real/virtual images. Used in magnifying glass, camera, projector. Concave lens (diverging): thinner in middle. Always forms virtual, erect, diminished image. Used in spectacles for myopia.",
                "formulas": [
                    "Lens formula: 1/v - 1/u = 1/f",
                    "Magnification: m = v/u = h'/h",
                    "Power of lens: P = 1/f (in metres). Unit: dioptre (D)",
                    "P of convex lens = positive, P of concave lens = negative",
                    "Power of combination: P = P1 + P2",
                ],
                "key_points": [
                    "Convex lens: f is positive",
                    "Concave lens: f is negative",
                    "1 dioptre = power of lens with focal length 1 metre",
                    "Object at 2F of convex lens -> image at 2F, same size, inverted",
                    "Object between F and optical centre -> virtual, erect, enlarged",
                ],
            },
        ],
    },
    "Electricity": {
        "concepts": [
            {
                "topic": "Electric Current and Circuit",
                "explanation": "Electric current is the flow of electric charges (electrons) through a conductor. Current flows from positive to negative terminal (conventional current). Unit: Ampere (A). 1 A = 1 coulomb per second.",
                "formulas": [
                    "I = Q/t (Current = Charge / Time)",
                    "1 A = 1 C/s",
                ],
                "key_points": [
                    "Current flows due to potential difference",
                    "Ammeter: measures current (connected in series)",
                    "Voltmeter: measures potential difference (connected in parallel)",
                    "Circuit must be closed for current to flow",
                ],
            },
            {
                "topic": "Ohm's Law",
                "explanation": "At constant temperature, the current flowing through a conductor is directly proportional to the potential difference across it. V = IR. The constant R is called resistance.",
                "formulas": [
                    "V = IR (Ohm's Law)",
                    "R = V/I",
                    "R = rho * L / A (rho = resistivity, L = length, A = cross-section area)",
                ],
                "key_points": [
                    "Resistance unit: Ohm (omega symbol)",
                    "Resistivity depends on material, not dimensions",
                    "Good conductors: low resistivity (copper, silver)",
                    "Insulators: very high resistivity (rubber, glass)",
                    "Resistance increases with length, decreases with area",
                    "Resistance increases with temperature for metals",
                ],
            },
            {
                "topic": "Series and Parallel Circuits",
                "explanation": "Series: components connected end-to-end, same current flows through all. Parallel: components connected across same two points, same voltage across all.",
                "formulas": [
                    "Series: R_total = R1 + R2 + R3",
                    "Series: V_total = V1 + V2 + V3, I is same everywhere",
                    "Parallel: 1/R_total = 1/R1 + 1/R2 + 1/R3",
                    "Parallel: I_total = I1 + I2 + I3, V is same across all",
                ],
                "key_points": [
                    "Series: total resistance increases, current decreases",
                    "Parallel: total resistance decreases, more current flows",
                    "Household appliances connected in parallel",
                    "If one bulb fuses in parallel, others still work",
                ],
            },
            {
                "topic": "Heating Effect of Current",
                "explanation": "When current flows through a resistor, electrical energy is converted to heat. This is called the heating effect of current or Joule's heating.",
                "formulas": [
                    "H = I^2 * R * t (Joule's law of heating)",
                    "H = V * I * t",
                    "H = V^2 * t / R",
                    "P = V * I = I^2 * R = V^2 / R (Electric power)",
                    "1 kWh = 3.6 x 10^6 J (1 unit of electricity)",
                ],
                "key_points": [
                    "Power unit: Watt (W), 1 W = 1 J/s",
                    "Commercial unit: kilowatt-hour (kWh) = 1 unit",
                    "Fuse wire: low melting point, high resistance (alloy of lead-tin)",
                    "Electric heater, iron, toaster use heating effect",
                ],
            },
        ],
    },
    "Magnetic Effects of Electric Current": {
        "concepts": [
            {
                "topic": "Magnetic Field and Field Lines",
                "explanation": "A magnetic field exists around a magnet or a current-carrying conductor. Field lines go from North to South outside the magnet. Inside, they go from South to North.",
                "formulas": [],
                "key_points": [
                    "Field lines never cross each other",
                    "Closer field lines = stronger magnetic field",
                    "Right-hand thumb rule: thumb points in current direction, curled fingers show field direction",
                ],
            },
            {
                "topic": "Electromagnet and Solenoid",
                "explanation": "A solenoid is a coil of many turns of wire. When current flows, it behaves like a bar magnet. An electromagnet is a solenoid with a soft iron core inside.",
                "formulas": [],
                "key_points": [
                    "Strength increases with: more turns, more current, iron core",
                    "Electromagnets used in: electric bells, cranes, MRI machines",
                    "Temporary magnet - loses magnetism when current stops",
                ],
            },
            {
                "topic": "Electric Motor",
                "explanation": "A device that converts electrical energy to mechanical energy. Works on the principle that a current-carrying conductor in a magnetic field experiences a force (Fleming's left-hand rule).",
                "formulas": [],
                "key_points": [
                    "Fleming's Left-Hand Rule: thumb=force, index=field(B), middle=current(I)",
                    "Components: armature coil, field magnets, split ring commutator, brushes",
                    "Commutator reverses current direction every half rotation",
                    "Used in: fans, washing machines, electric cars",
                ],
            },
            {
                "topic": "Electromagnetic Induction",
                "explanation": "When a conductor moves in a magnetic field (or magnetic field changes around a conductor), an EMF is induced. This is electromagnetic induction (Faraday's law).",
                "formulas": [],
                "key_points": [
                    "Fleming's Right-Hand Rule: thumb=motion, index=field, middle=induced current",
                    "Generator: converts mechanical energy to electrical energy",
                    "AC generator: produces alternating current (changes direction)",
                    "DC generator: has commutator, produces direct current",
                    "India: AC frequency 50 Hz, voltage 220V",
                ],
            },
        ],
    },
    "Sources of Energy": {
        "concepts": [
            {
                "topic": "Conventional Sources",
                "explanation": "Fossil fuels (coal, petroleum, natural gas) formed over millions of years from dead organisms. They are non-renewable.",
                "formulas": [],
                "key_points": [
                    "Thermal power plant: burns fossil fuel -> steam -> turbine -> generator",
                    "Hydro power: potential energy of water -> kinetic -> electrical",
                    "Biomass: cow dung, wood, crop waste. Bio-gas plant produces methane",
                    "Wind energy: kinetic energy of wind turns turbine",
                ],
            },
            {
                "topic": "Non-conventional Sources",
                "explanation": "Renewable energy sources that won't run out: solar, wind, tidal, geothermal, nuclear.",
                "formulas": [],
                "key_points": [
                    "Solar cell: converts sunlight directly to electricity (photovoltaic)",
                    "Solar panel: many solar cells connected",
                    "Nuclear energy: fission of Uranium-235, very high energy per atom",
                    "Nuclear fusion: combining light nuclei (hydrogen -> helium), powers the Sun",
                    "Geothermal: heat from inside Earth",
                    "Tidal energy: rise and fall of sea water due to moon's gravity",
                ],
            },
        ],
    },
    "Human Eye and Colourful World": {
        "concepts": [
            {
                "topic": "Human Eye",
                "explanation": "Eye works like a camera. Cornea refracts most light. Lens fine-tunes focus. Image forms on retina (inverted, real). Brain interprets it as erect.",
                "formulas": [
                    "Power of accommodation: ability of eye lens to change focal length",
                    "Near point (least distance of distinct vision): 25 cm for normal eye",
                    "Far point: infinity for normal eye",
                ],
                "key_points": [
                    "Iris controls pupil size (amount of light entering)",
                    "Ciliary muscles change lens shape for focusing",
                    "Retina has rod cells (dim light) and cone cells (color vision)",
                ],
            },
            {
                "topic": "Defects of Vision",
                "explanation": "Myopia (near-sightedness): can't see far objects. Image forms before retina. Corrected by concave lens. Hypermetropia (far-sightedness): can't see near objects. Image forms behind retina. Corrected by convex lens. Presbyopia: old age, lens loses flexibility. Corrected by bifocal lens.",
                "formulas": [],
                "key_points": [
                    "Myopia: eyeball too long or lens too curved. Concave lens corrects.",
                    "Hypermetropia: eyeball too short. Convex lens corrects.",
                    "Presbyopia: ciliary muscles weaken with age. Bifocal lens.",
                    "Cataract: lens becomes opaque. Surgery needed.",
                ],
            },
            {
                "topic": "Dispersion and Scattering",
                "explanation": "White light splits into 7 colors (VIBGYOR) when passing through a prism. This is dispersion. Scattering of light by atmosphere causes blue sky, red sunrise/sunset.",
                "formulas": [],
                "key_points": [
                    "VIBGYOR: Violet, Indigo, Blue, Green, Yellow, Orange, Red",
                    "Violet bends most, Red bends least (shortest to longest wavelength)",
                    "Rainbow: dispersion by water droplets",
                    "Blue sky: blue light scattered most (Rayleigh scattering)",
                    "Red sunrise/sunset: blue scattered away, red reaches us",
                    "Tyndall effect: scattering by colloidal particles (headlights in fog)",
                ],
            },
        ],
    },
}


SYNONYMS = {
    'sky blue': 'scattering blue sky rayleigh',
    'blue sky': 'scattering blue sky rayleigh',
    'red sunset': 'scattering red sunrise sunset',
    'rainbow': 'dispersion rainbow prism vibgyor',
    'short sight': 'myopia near-sighted concave',
    'long sight': 'hypermetropia far-sighted convex',
    'power cut': 'fuse circuit breaker',
    'bulb glow': 'heating effect current resistance',
    'how motor works': 'electric motor fleming left hand',
    'how generator works': 'electromagnetic induction generator',
    'battery': 'electric current potential difference cell',
}


def find_answer(question, chapter=None):
    """Search knowledge base for the best matching answer."""
    question_lower = question.lower()

    # Expand question with synonyms
    for trigger, expansion in SYNONYMS.items():
        if trigger in question_lower:
            question_lower += ' ' + expansion
    best_match = None
    best_score = 0

    search_chapters = PHYSICS_10TH
    if chapter and chapter in PHYSICS_10TH:
        search_chapters = {chapter: PHYSICS_10TH[chapter]}

    for ch_name, ch_data in search_chapters.items():
        for concept in ch_data['concepts']:
            score = 0
            text = (concept['topic'] + ' ' + concept['explanation']).lower()

            # Check keyword matches
            q_words = set(question_lower.split())
            all_text = (text + ' ' + ' '.join(concept['key_points']).lower() +
                        ' ' + ' '.join(concept.get('formulas', [])).lower())

            for word in q_words:
                if len(word) > 2 and word in all_text:
                    score += 2
                # Exact phrase matches get extra weight
                if len(word) > 3:
                    # Count occurrences in all text
                    count = all_text.count(word)
                    if count >= 2:
                        score += count

            # Boost for topic name match
            if concept['topic'].lower() in question_lower:
                score += 15
            for word in concept['topic'].lower().split():
                if len(word) > 3 and word in question_lower:
                    score += 4

            # Multi-word phrase matching
            two_word_phrases = [question_lower[i:].split()[:2] for i in range(len(question_lower)) if question_lower[i] != ' ']
            for phrase in set(tuple(p) for p in two_word_phrases if len(p) == 2):
                phrase_str = ' '.join(phrase)
                if len(phrase_str) > 6 and phrase_str in all_text:
                    score += 5

            if score > best_score:
                best_score = score
                best_match = {
                    'chapter': ch_name,
                    'topic': concept['topic'],
                    'explanation': concept['explanation'],
                    'formulas': concept.get('formulas', []),
                    'key_points': concept['key_points'],
                    'score': score,
                }

    return best_match


def format_as_maxwell(match, question):
    """Format answer in Maxwell's professor style."""
    if not match:
        return "I don't have specific information on this topic in my knowledge base yet. However, I recommend checking your NCERT textbook Chapter on this topic."

    resp = f"**{match['topic']}**\n\n"
    resp += f"{match['explanation']}\n\n"

    if match['formulas']:
        resp += "**Key Formulas:**\n"
        for f in match['formulas']:
            resp += f"- `{f}`\n"
        resp += "\n"

    resp += "**Important Points:**\n"
    for kp in match['key_points']:
        resp += f"- {kp}\n"

    resp += f"\n*Chapter: {match['chapter']}*"
    return resp


def format_as_ziggy(match, question):
    """Format answer in Ziggy's fun friend style."""
    if not match:
        return "Hmm, that's a tricky one! I don't have that in my brain yet, but check your NCERT book - it's got the answer for sure!"

    resp = f"Yo! Great question! Let's talk about **{match['topic']}**!\n\n"
    resp += f"{match['explanation']}\n\n"

    if match['formulas']:
        resp += "Here are the formulas you NEED to remember:\n"
        for f in match['formulas']:
            resp += f"- `{f}`\n"
        resp += "\n"

    resp += "Quick facts to remember:\n"
    for i, kp in enumerate(match['key_points'][:5]):
        resp += f"{i+1}. {kp}\n"

    resp += f"\nThis is from *{match['chapter']}* - super important for exams!"
    return resp


def format_as_sage(match, question):
    """Format answer in Sage's storyteller style."""
    if not match:
        return "That is a wonderful question, seeker of knowledge. While I do not have that specific answer in my collection of wisdom, the path to understanding lies in your textbook."

    resp = f"Ah, you ask about **{match['topic']}**. Let me share this knowledge with you.\n\n"
    resp += f"{match['explanation']}\n\n"

    if match['formulas']:
        resp += "The mathematical language of nature tells us:\n"
        for f in match['formulas']:
            resp += f"- `{f}`\n"
        resp += "\n"

    resp += "Remember these pearls of wisdom:\n"
    for kp in match['key_points']:
        resp += f"- {kp}\n"

    resp += f"\n*From the chapter: {match['chapter']}. Knowledge is power, young scholar.*"
    return resp


def get_knowledge_answer(bot_name, question, chapter=None):
    """Get answer from knowledge base, formatted for the bot personality."""
    match = find_answer(question, chapter)

    if bot_name == 'maxwell':
        return format_as_maxwell(match, question)
    elif bot_name == 'ziggy':
        return format_as_ziggy(match, question)
    else:
        return format_as_sage(match, question)
