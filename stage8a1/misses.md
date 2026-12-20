# Review of the 91 missed locations in D

Zero-based indices refer to the [unchanged D inputs](../stage8a/independent.jsonl). The reference shows the single edit in the annotation. Other errors may remain. It is a proposed reading even where the engine intentionally offers no edit. The [structured ledger](misses.jsonl) adds offsets, principle, sentence ranges and dependency tokens. See the [editorial audit](editorial-audit.md) for possible disagreements.

|Cause|Before|Recovered|Remaining|
|---|---:|---:|---:|
|A · Existing rule defect|4|4|0|
|D · Incorrect parse|12|2|10|
|E · Narrow detection conditions|62|62|0|
|G · Profile gate|3|0|3|
|H · Competing ownership|1|0|1|
|I · Ambiguity|4|0|4|
|J · Context needed|5|1|4|

## 22 locations still unmatched

### D40 · commas.supplement · deferred

> The ring, which had looked solid from below dissolved into dust.
>
> Reference → The ring, which had looked solid from below, dissolved into dust.

- **D · Incorrect parse** — Dissolved attached to the relative as a participial modifier
- **Approach** — Require an independent matrix predicate before closing the relative
- **Risk** — The modifier could describe the ring within the relative

### D62 · grammar.agreement · deferred

> The door to the cellar open only from the outside.
>
> Reference → The door to the cellar opens only from the outside.

- **D · Incorrect parse** — Open analyzed as a noun under to
- **Approach** — Require evidence of a missing predicate before reanalysis
- **Risk** — An adjective or deliberate fragment is possible

### D64 · commas.compound · deferred

> We drank tea from jam jars for the good cups had been sold.
>
> Reference → We drank tea from jam jars, for the good cups had been sold.

- **D · Incorrect parse** — Causal for analyzed as preposition taking cups as object
- **Approach** — Require a finite second statement with its own subject
- **Risk** — Prepositional for is common

### D106 · commas.tag_question · profile retained

> “You left it here didn't you?”
>
> Reference → “You left it here, didn't you?”

- **G · Profile gate** — Confirmation-tag switch off under Strict
- **Approach** — Retain the independent optional switch
- **Risk** — Do not override house style

### D115 · commas.address · deferred

> “Arthur keep your voice down. It’s just paper.”
>
> Reference → “Arthur, keep your voice down. It’s just paper.”

- **D · Incorrect parse** — Name tagged as command subject, no vocative
- **Approach** — Require vocative or narrow unambiguous imperative evidence
- **Risk** — Capitalized word could be the subject

### D162 · grammar.agreement · deferred

> Every day she cut the onion in half and holds it under the tap.
>
> Reference → Every day she cuts the onion in half and holds it under the tap.

- **I · Ambiguity** — Cut can be past, present or bare, and either verb might need repair
- **Approach** — Leave tense choice to author
- **Risk** — Changing cut or holds changes narrative time

### D186 · commas.intro_clause · deferred

> While we waited a mouse climbed into the bowl.
>
> Reference → While we waited, a mouse climbed into the bowl.

- **D · Incorrect parse** — Mouse attached as object of waited
- **Approach** — Require independent finite clause after the intransitive opening
- **Risk** — Object versus next subject ambiguity

### D209 · commas.intro_clause · deferred

> If a dream weighs more than a pound I call security.
>
> Reference → If a dream weighs more than a pound, I call security.

- **D · Incorrect parse** — Main predicate attached as relative to pound
- **Approach** — Confirm clause separation before proposing an edit
- **Risk** — Pronoun may introduce a reduced relative

### D215 · commas.supplement · deferred

> My supervisor, who knows everyone gives me a warning.
>
> Reference → My supervisor, who knows everyone, gives me a warning.

- **D · Incorrect parse** — Everyone taken as subject of embedded complement
- **Approach** — Require separate main predicate for closing comma
- **Risk** — Knows can license a full embedded clause

### D227 · punctuation.pronoun_possessive · raw hit, scorer assigns spelling first

> The other one is your's to keep.
>
> Reference → The other one is yours to keep.

- **H · Competing ownership** — Raw punctuation hit removed by frozen scorer because spelling already offers yours
- **Approach** — Preserve desktop punctuation ownership and separately report raw hit
- **Risk** — Disabling punctuation must leave spelling available

### D244 · grammar.then_than · profile retained

> “Shorter then what?”
>
> Reference → “Shorter than what?”

- **G · Profile gate** — Spoken grammar off and elliptical target unsupported
- **Approach** — Preserve voice and require explicit comparison
- **Risk** — Dialogue register

### D281 · grammar.agreement · deferred

> All I could see were a line of dark footprints.
>
> Reference → All I could see was a line of dark footprints.

- **I · Ambiguity** — Fused relative permits notional agreement
- **Approach** — Review intended focus of all and complement
- **Risk** — Plural footprints could govern notional agreement

### D285 · grammar.agreement · deferred

> What I can't see are the place where we left the car.
>
> Reference → What I can't see is the place where we left the car.

- **I · Ambiguity** — What clause has no ordinary noun head
- **Approach** — Review pseudo-cleft and focus manually
- **Risk** — Recast may change emphasis or referent

### D301 · grammar.agreement · deferred

> The bells on the breakwater rings three times at dawn.
>
> Reference → The bells on the breakwater ring three times at dawn.

- **D · Incorrect parse** — Rings tagged as nominal object of on
- **Approach** — Require finite predicate evidence
- **Risk** — Rings could be physical objects

### D303 · grammar.agreement · deferred

> A white bird circle over the wreck.
>
> Reference → A white bird circles over the wreck.

- **D · Incorrect parse** — Bird tagged as compound under circle
- **Approach** — Require lexical predicate evidence
- **Risk** — A bird circle could name a formation

### D353 · grammar.then_than · profile retained

> “It was brighter then the moon.”
>
> Reference → “It was brighter than the moon.”

- **G · Profile gate** — Quoted grammar excluded by profile
- **Approach** — Retain dialogue settings
- **Risk** — Intentional character speech

### D367 · dialogue.tag_punctuation · deferred

> “It's in the file.” I tell him.
>
> Reference → “It's in the file,” I tell him.

- **J · Context needed** — Tell with indirect object outside reporting vocabulary
- **Approach** — Require attribution evidence before changing a period
- **Risk** — A new sentence can narrate another act

### D383 · commas.intro_clause · deferred

> “When I turned around the glass was gone.”
>
> Reference → “When I turned around, the glass was gone.”

- **D · Incorrect parse** — Glass read as object of turned and quote precedes marker
- **Approach** — Require reliable second subject in speech
- **Risk** — Phrasal verb can be transitive

### D399 · dialogue.tag_punctuation · deferred

> “Yes.” I lie.
>
> Reference → “Yes,” I lie.

- **J · Context needed** — Lie can denote speech or physical action
- **Approach** — Leave period pending speaker intent
- **Risk** — Attribution changes meaning

### D447 · commas.predicate · deferred

> Pull it toward you, and lift the catch.
>
> Reference → Pull it toward you and lift the catch.

- **I · Ambiguity** — Imperatives without overt subject outside predicate rule
- **Approach** — Preserve optional rhetorical pause
- **Risk** — Contrast and emphasis

### D449 · punctuation.its_contraction · deferred

> Tell Dad its time he wrote to me himself.
>
> Reference → Tell Dad it's time he wrote to me himself.

- **J · Context needed** — Time can be possessed or introduce a clause
- **Approach** — Require stronger it is time frame
- **Risk** — Time may belong to something

### D475 · grammar.whose · deferred

> I never ask him whose buried under the floor.
>
> Reference → I never ask him who's buried under the floor.

- **J · Context needed** — Embedded whose plus participle outside question frame
- **Approach** — Require unambiguous missing auxiliary
- **Risk** — Possessive ellipsis can be meaningful


## 69 locations recovered

### D5 · commas.tag_before · recovered

> “Do you hear a ticking sound” the pilot asks.
>
> Reference → “Do you hear a ticking sound?” the pilot asks.

- **E · Narrow detection conditions** — Attribution accepted names and pronouns only
- **Approach** — Constrain a common-noun speaker to a question followed by asks or asked
- **Risk** — A new independent action can follow speech

### D12 · punctuation.its_possessive · recovered

> It lowers it's head to let me climb aboard.
>
> Reference → It lowers its head to let me climb aboard.

- **E · Narrow detection conditions** — Present transitive verb missing from possession frame
- **Approach** — Extend inflections governing body parts
- **Risk** — Do not change a complement meaning it is

### D17 · grammar.then_than · recovered

> Gravity is more expensive then oxygen out here.
>
> Reference → Gravity is more expensive than oxygen out here.

- **E · Narrow detection conditions** — Periphrastic comparative absent
- **Approach** — Require more plus scalar adjective and comparison target
- **Risk** — Then can introduce the next event

### D23 · grammar.agreement · recovered

> Inside the antenna housing are a nest of copper wire.
>
> Reference → Inside the antenna housing is a nest of copper wire.

- **D · Incorrect parse** — Postposed singular tagged as attribute
- **Approach** — Check fronted location, article and noun without another subject
- **Risk** — A number of can take plural agreement

### D39 · grammar.agreement · recovered

> At noon the captain give us our choice of planets.
>
> Reference → At noon the captain gives us our choice of planets.

- **E · Narrow detection conditions** — Subject and present form outside lexicon, VB root
- **Approach** — Check determined head and bare root with explicit subject
- **Risk** — Imperatives and subjunctives also use base forms

### D47 · grammar.agreement · recovered

> Over the hatch hangs two silver bells.
>
> Reference → Over the hatch hang two silver bells.

- **E · Narrow detection conditions** — Over omitted from fronted locations
- **Approach** — Accept over with positional predicate and counted subject
- **Risk** — Measures can form a single unit

### D49 · commas.intro_clause · recovered

> As the ship turns we catch a glimpse of our old house.
>
> Reference → As the ship turns, we catch a glimpse of our old house.

- **E · Narrow detection conditions** — As absent from dependent markers
- **Approach** — Require parsed adverbial clause with independent main subject
- **Risk** — As if may introduce a complement

### D51 · commas.intro_clause · recovered

> By the time we got there the fruit had all been picked.
>
> Reference → By the time we got there, the fruit had all been picked.

- **E · Narrow detection conditions** — By the time analyzed as a preposition plus relative
- **Approach** — Locate the separate matrix subject after a finite time clause
- **Risk** — A noun phrase may be part of the time clause

### D53 · grammar.agreement · recovered

> A blackbird with white wings were watching from the fence.
>
> Reference → A blackbird with white wings was watching from the fence.

- **E · Narrow detection conditions** — Unknown common head and no singular past path
- **Approach** — Use article, head and finite progressive auxiliary
- **Risk** — Hypothetical were

### D56 · grammar.agreement · recovered

> Nobody in the village were prepared for a trial.
>
> Reference → Nobody in the village was prepared for a trial.

- **A · Existing rule defect** — Known indefinite subject but no were to was path
- **Approach** — Check passive auxiliary outside hypothetical frames
- **Risk** — Counterfactual nobody were

### D74 · grammar.agreement · recovered

> The last six apples was already in baskets.
>
> Reference → The last six apples were already in baskets.

- **E · Narrow detection conditions** — Unlisted counted plural
- **Approach** — Use numeric modifier and plural tag
- **Risk** — Time and money totals can be singular

### D82 · commas.appositive · recovered

> My aunt, a gifted liar denied everything.
>
> Reference → My aunt, a gifted liar, denied everything.

- **E · Narrow detection conditions** — Only named possessive appositives supported
- **Approach** — Close a short article-led renaming phrase before its shared verb
- **Risk** — Two coordinated subjects might need a conjunction

### D88 · grammar.to_too · recovered

> We spent two much on the funeral.
>
> Reference → We spent too much on the funeral.

- **E · Narrow detection conditions** — Excess before much absent
- **Approach** — Select degree after spending and consumption predicates
- **Risk** — Two is valid before a count noun

### D97 · grammar.agreement · recovered

> Behind the mill was three shallow graves.
>
> Reference → Behind the mill were three shallow graves.

- **E · Narrow detection conditions** — Locative inversion supported only positional lexical verbs
- **Approach** — Add past copula before counted objects
- **Risk** — An amount can be singular

### D120 · punctuation.its_possessive · recovered

> I folded the coat along it's old creases.
>
> Reference → I folded the coat along its old creases.

- **E · Narrow detection conditions** — Part inventory and adjective window too narrow
- **Approach** — Allow age modifiers on a possessed part after spatial preposition
- **Risk** — A following predicate may mean it is

### D129 · grammar.then_than · recovered

> Her eyes were a shade lighter then I remembered.
>
> Reference → Her eyes were a shade lighter than I remembered.

- **E · Narrow detection conditions** — Comparative and clausal comparison absent
- **Approach** — Allow pronoun-led comparison after lighter
- **Risk** — Temporal then remains possible without complement

### D136 · commas.tag_before · recovered

> "Tell me where you found it" I say.
>
> Reference → "Tell me where you found it," I say.

- **E · Narrow detection conditions** — Base say absent from speech list
- **Approach** — Accept first-person reporting verb
- **Risk** — Independent assertion after speech

### D151 · grammar.agreement · recovered

> A pot of beans were simmering at the back of the stove.
>
> Reference → A pot of beans was simmering at the back of the stove.

- **E · Narrow detection conditions** — Head outside lexicon and past progressive unsupported
- **Approach** — Use singular head above of phrase with finite auxiliary
- **Risk** — Collectives and measures vary

### D153 · commas.intro_clause · recovered

> As soon as I lifted the lid the noise stopped.
>
> Reference → As soon as I lifted the lid, the noise stopped.

- **E · Narrow detection conditions** — Marker attaches to soon instead of first token
- **Approach** — Use multiword opening and matrix dependency
- **Risk** — Avoid splitting an internal phrase

### D155 · grammar.article · recovered

> I stirred the rice with an wooden spoon.
>
> Reference → I stirred the rice with a wooden spoon.

- **E · Narrow detection conditions** — Unlisted consonant onset
- **Approach** — Extend checked sound list
- **Risk** — Pronunciation of unfamiliar words

### D158 · grammar.agreement · recovered

> Every one of her knives have a name.
>
> Reference → Every one of her knives has a name.

- **E · Narrow detection conditions** — Narrow one of complement whitelist
- **Approach** — Use object of preposition with head one
- **Risk** — One and another requires plural

### D161 · grammar.agreement · recovered

> The yolks was as bright as coins in a pool.
>
> Reference → The yolks were as bright as coins in a pool.

- **E · Narrow detection conditions** — Unlisted determined plural
- **Approach** — Add count noun evidence before past copula
- **Risk** — Plural-looking singulars

### D165 · grammar.then_than · recovered

> In less then a minute, the plate was bare.
>
> Reference → In less than a minute, the plate was bare.

- **E · Narrow detection conditions** — Less and article-led target absent
- **Approach** — Recognize scalar comparison before noun phrase
- **Risk** — Then can be temporal

### D175 · grammar.agreement · recovered

> The flour on his sleeves are a dead giveaway.
>
> Reference → The flour on his sleeves is a dead giveaway.

- **E · Narrow detection conditions** — Mass noun head outside lexicon
- **Approach** — Check determined singular head above on phrase
- **Risk** — Collective readings

### D179 · grammar.to_too · recovered

> I paid to little attention to the smell of gas.
>
> Reference → I paid too little attention to the smell of gas.

- **E · Narrow detection conditions** — Degree before little absent
- **Approach** — Check amount after pay
- **Risk** — A recipient can begin with Little

### D201 · grammar.agreement · recovered

> Every night a different pair of eyes look out of the mirror.
>
> Reference → Every night a different pair of eyes looks out of the mirror.

- **E · Narrow detection conditions** — Pair and look outside restricted lexicon
- **Approach** — Use article-led pair as head and present predicate
- **Risk** — Notional plural possible for pair

### D211 · grammar.agreement · recovered

> One of them have a tattoo of a sleeping dog.
>
> Reference → One of them has a tattoo of a sleeping dog.

- **E · Narrow detection conditions** — Pronoun complement outside one of whitelist
- **Approach** — Use parsed of object
- **Risk** — A following coordinate can pluralize the subject

### D217 · grammar.agreement · recovered

> The file lie open on my desk as I write this.
>
> Reference → The file lies open on my desk as I write this.

- **E · Narrow detection conditions** — File and present lie unsupported
- **Approach** — Use determined singular and present pair only
- **Risk** — Past lay and lied differ in meaning

### D219 · grammar.then_than · recovered

> It is longer then the rest of my name put together.
>
> Reference → It is longer than the rest of my name put together.

- **E · Narrow detection conditions** — Longer absent from comparative inventory
- **Approach** — Extend scalar comparison
- **Risk** — Temporal then without a target

### D221 · grammar.agreement · recovered

> Today the mice has sent us a cathedral.
>
> Reference → Today the mice have sent us a cathedral.

- **E · Narrow detection conditions** — Irregular plural not known
- **Approach** — Use plural tag and irregular form
- **Risk** — Proper names or singular titles

### D223 · grammar.agreement · recovered

> The cat who patrols the aisles were asleep at the time.
>
> Reference → The cat who patrols the aisles was asleep at the time.

- **E · Narrow detection conditions** — Unlisted antecedent and singular past gap
- **Approach** — Use main subject across relative
- **Risk** — Hypothetical were

### D231 · grammar.agreement · recovered

> Two drops of it is sliding down the wall, enough to stain the whole lake.
>
> Reference → Two drops of it are sliding down the wall, enough to stain the whole lake.

- **E · Narrow detection conditions** — Plural with numeric modifier outside lexicon
- **Approach** — Check counted head above of it
- **Risk** — Measured volume can be a unit

### D235 · grammar.agreement · recovered

> The man at the tiller do not appear to be breathing.
>
> Reference → The man at the tiller does not appear to be breathing.

- **E · Narrow detection conditions** — Subject outside whitelist
- **Approach** — Use main head above at phrase and finite do
- **Risk** — Do can begin a command

### D238 · commas.intro_clause · recovered

> By the time I reach the pier the boat is empty.
>
> Reference → By the time I reach the pier, the boat is empty.

- **E · Narrow detection conditions** — By the time not an opening trigger
- **Approach** — Confirm time relative and matrix subject
- **Risk** — Other uses of by

### D241 · grammar.modal_base · recovered

> The supervisor says I must makes one.
>
> Reference → The supervisor says I must make one.

- **E · Narrow detection conditions** — Make missing from morphology
- **Approach** — Add modal base family
- **Risk** — Modal homographs

### D248 · grammar.agreement · recovered

> A stranger with two dogs are waiting outside my booth.
>
> Reference → A stranger with two dogs is waiting outside my booth.

- **E · Narrow detection conditions** — Unlisted singular head separated by plural phrase
- **Approach** — Follow subject dependency to progressive auxiliary
- **Risk** — A coordinated subject can be plural

### D253 · commas.intro_clause · recovered

> As I reached across him a loose coin fell from his shirt.
>
> Reference → As I reached across him, a loose coin fell from his shirt.

- **E · Narrow detection conditions** — As not supported
- **Approach** — Check main subject after adverbial subtree
- **Risk** — Comparative as

### D265 · grammar.agreement · recovered

> His boots was still polished to a shine.
>
> Reference → His boots were still polished to a shine.

- **E · Narrow detection conditions** — Possessive determiner and plural outside lexicon
- **Approach** — Confirm known plural and past copula
- **Risk** — Pair names and collective readings

### D271 · grammar.participle · recovered

> She had came to collect the rent.
>
> Reference → She had come to collect the rent.

- **E · Narrow detection conditions** — Come absent from perfect morphology
- **Approach** — Add come family
- **Risk** — Past came can be finite elsewhere

### D296 · grammar.agreement · recovered

> The window behind her were full of summer.
>
> Reference → The window behind her was full of summer.

- **A · Existing rule defect** — Known singular but past were not checked
- **Approach** — Add guarded indicative past agreement
- **Risk** — Irrealis

### D329 · grammar.agreement · recovered

> A narrow strip of paper have been glued across his name.
>
> Reference → A narrow strip of paper has been glued across his name.

- **E · Narrow detection conditions** — Unlisted head with auxiliary chain
- **Approach** — Use singular head and finite have before been
- **Risk** — Partitive readings

### D335 · grammar.passed · recovered

> Then the box rises passed my shoulder.
>
> Reference → Then the box rises past my shoulder.

- **E · Narrow detection conditions** — Rise absent from motion frame
- **Approach** — Extend directional predicate list
- **Risk** — Passive passed is valid

### D341 · grammar.agreement · recovered

> In the distance a vessel with red sails wait for the water to fall.
>
> Reference → In the distance a vessel with red sails waits for the water to fall.

- **E · Narrow detection conditions** — Vessel outside lexicon and wait tagged bare
- **Approach** — Use determined subject and bare main predicate
- **Risk** — Embedded subjunctive

### D349 · grammar.agreement · recovered

> Inside is two perfectly dry shoes.
>
> Reference → Inside are two perfectly dry shoes.

- **E · Narrow detection conditions** — Adverb-led copular inversion absent
- **Approach** — Check counted noun after locative and copula
- **Risk** — Predicative totals

### D361 · grammar.agreement · recovered

> The lamp above the witness were beginning to swing.
>
> Reference → The lamp above the witness was beginning to swing.

- **A · Existing rule defect** — Known lamp but no singular were path
- **Approach** — Handle progressive past auxiliary
- **Risk** — Conditional were

### D363 · grammar.agreement · recovered

> One of the jurors raise a hand and asks to leave.
>
> Reference → One of the jurors raises a hand and asks to leave.

- **E · Narrow detection conditions** — Raise absent from present pairs
- **Approach** — Use one above of phrase and known predicate
- **Risk** — Do not change the already correct second verb

### D381 · grammar.article · recovered

> The witness takes a enormous breath.
>
> Reference → The witness takes an enormous breath.

- **E · Narrow detection conditions** — Unlisted vowel onset
- **Approach** — Add established pronunciation
- **Risk** — Initialisms may differ

### D391 · grammar.agreement · recovered

> The umbrellas in the back row opens almost as one.
>
> Reference → The umbrellas in the back row open almost as one.

- **E · Narrow detection conditions** — Unlisted plural head above prepositional phrase
- **Approach** — Expand checked count forms
- **Risk** — Nearest noun is singular

### D395 · grammar.then_than · recovered

> The water is rising faster then it did last week.
>
> Reference → The water is rising faster than it did last week.

- **E · Narrow detection conditions** — Pronoun clause after comparative unsupported
- **Approach** — Permit clausal target
- **Risk** — Then can introduce chronology

### D405 · grammar.agreement · recovered

> She thinks the trees is sick this year.
>
> Reference → She thinks the trees are sick this year.

- **E · Narrow detection conditions** — Embedded plural not in vocabulary
- **Approach** — Use local subject of complement
- **Risk** — Do not copy main subject number

### D409 · grammar.agreement · recovered

> His last letter have been pinned to the wall as a warning.
>
> Reference → His last letter has been pinned to the wall as a warning.

- **E · Narrow detection conditions** — Unknown singular with passive chain
- **Approach** — Check determined head and finite auxiliary
- **Risk** — Nonfinite have

### D413 · grammar.affect · conditional explanation only

> A knot in the wrong place can effect your pay.
>
> Reference → A knot in the wrong place can affect your pay.

- **J · Context needed** — Effect can mean bring about, pay outside review list
- **Approach** — Offer conditional explanation only for influence reading
- **Risk** — Do not assert intended sense

### D415 · grammar.participle · recovered

> I've broke five this week.
>
> Reference → I've broken five this week.

- **E · Narrow detection conditions** — Contracted have omitted from trigger and auxiliary check
- **Approach** — Recognize both apostrophe forms before participle
- **Risk** — Do not alter apostrophe style

### D421 · punctuation.its_possessive · recovered

> They've painted it's doors a dreadful shade of pink.
>
> Reference → They've painted its doors a dreadful shade of pink.

- **E · Narrow detection conditions** — Paint absent from transitive frames
- **Approach** — Recognize paint with possessed part
- **Risk** — It is may start a separate clause

### D423 · grammar.agreement · recovered

> The younger one play a silver flute on the balcony.
>
> Reference → The younger one plays a silver flute on the balcony.

- **E · Narrow detection conditions** — Modified one and bare play absent
- **Approach** — Use determiner on one and bare main predicate
- **Risk** — Bare infinitive

### D431 · grammar.agreement · recovered

> The bride and groom was both late to the church.
>
> Reference → The bride and groom were both late to the church.

- **E · Narrow detection conditions** — Unknown coordinate members
- **Approach** — Require both as additional plurality evidence
- **Risk** — Fixed units such as bed and breakfast

### D435 · grammar.could_have · recovered

> The priest could of danced all night.
>
> Reference → The priest could have danced all night.

- **E · Narrow detection conditions** — Regular participle outside short list
- **Approach** — Check modal of before regular participle
- **Risk** — Of course is legitimate

### D437 · grammar.article · recovered

> We put the cake under an table and went on dancing.
>
> Reference → We put the cake under a table and went on dancing.

- **E · Narrow detection conditions** — Table absent from onset list
- **Approach** — Extend checked consonants
- **Risk** — Unfamiliar pronunciation

### D439 · grammar.would_have · recovered

> You would of liked the groom even more.
>
> Reference → You would have liked the groom even more.

- **E · Narrow detection conditions** — Liked absent from allowed participles
- **Approach** — Recognize regular participles under modal
- **Risk** — Avoid treating prepositional of in an aside as have

### D443 · grammar.agreement · recovered

> I want to see how much the cherry trees has grown.
>
> Reference → I want to see how much the cherry trees have grown.

- **E · Narrow detection conditions** — Unlisted embedded head with perfect auxiliary
- **Approach** — Follow actual subject dependency
- **Risk** — Interrogative framing and embedded predicates

### D445 · commas.intro_clause · recovered

> If it's raining take the picture from the kitchen.
>
> Reference → If it's raining, take the picture from the kitchen.

- **E · Narrow detection conditions** — Main command lacks explicit subject
- **Approach** — Allow finite condition ending in progressive before bare root
- **Risk** — Do not split subjectless complements

### D453 · grammar.agreement · recovered

> Some of the children has more fingers than they used to.
>
> Reference → Some of the children have more fingers than they used to.

- **E · Narrow detection conditions** — Some has variable number
- **Approach** — Use plural complement of some of
- **Risk** — Mass complement is singular

### D457 · commas.splice · recovered

> It blinks, I drop my keys.
>
> Reference → It blinks; I drop my keys.

- **D · Incorrect parse** — First predicate tagged parataxis
- **Approach** — Allow present parataxis with two explicit statements
- **Risk** — Comment clauses and dialogue tags

### D459 · grammar.agreement · recovered

> The woman who paid for it do not.
>
> Reference → The woman who paid for it does not.

- **E · Narrow detection conditions** — Unlisted head followed by relative and elliptical do
- **Approach** — Check finite main do beyond relative
- **Risk** — Elliptical voice

### D463 · grammar.agreement · recovered

> In winter it were taller than the house.
>
> Reference → In winter it was taller than the house.

- **A · Existing rule defect** — No indicative singular past path for it
- **Approach** — Guard were by hypothetical context
- **Risk** — Subjunctive were

### D471 · grammar.agreement · recovered

> Its citizens pays their taxes in buttons.
>
> Reference → Its citizens pay their taxes in buttons.

- **E · Narrow detection conditions** — Unlisted plural and pay outside morphology
- **Approach** — Use possessive determiner and present forms
- **Risk** — Pay may be a noun

### D481 · grammar.agreement · recovered

> The keepers hangs on to the rail and wave.
>
> Reference → The keepers hang on to the rail and wave.

- **E · Narrow detection conditions** — Unknown plural head and hangs outside present table
- **Approach** — Use parsed subject with present pair
- **Risk** — Do not infer second predicate from misattached noun

### D495 · grammar.should_have · recovered

> I should of sold it when I had the chance.
>
> Reference → I should have sold it when I had the chance.

- **E · Narrow detection conditions** — Sold absent from verified participles
- **Approach** — Extend irregular forms
- **Risk** — Avoid changing unrelated of

### D499 · grammar.agreement · recovered

> The jars is empty, the room is full of light.
>
> Reference → The jars are empty, the room is full of light.

- **E · Narrow detection conditions** — Unlisted plural in first of two clauses
- **Approach** — Use local subject independently of splice
- **Risk** — Do not suppress adjacent punctuation

