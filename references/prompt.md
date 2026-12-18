# Analysis prompt

You are annotating an existing launch film for an editor who needs to reconstruct its pacing and understand the creative decisions. Watch in order. First describe what is verifiable with sound off, then reconcile it with the audio. Work from the actual frames even if a published breakdown is available. Keep observations, measurements and interpretation distinct.

**Pass 1 · Segment.** A scene is one continuous shot, or a coherent visual state within a continuous move. Record the first frame of each new shot, including fast inserts and brief distinct logo treatments. Inspect adjacent frames. A flash, focus change, cursor click, moving highlight, vibration, compression noise or keypress alone rarely warrants a split. Also search between detections for title cards on black, major changes of subject, and new tasks in one uninterrupted interface. Keep a continuous animation together until the dominant action, subject or visual setting changes. For a dissolve use the first frame dominated by the incoming subject. Inspect the reveal itself. If there is an intermediate composition with its own readable action (for instance two panels separate before a three-way comparison), record it as a short scene inside the same sequence. Label an editorial boundary within continuous motion as such. Include opening darkness, final holds and all intervening frames. Keyframe = the clearest informative frame of each scene, including the completed result where appropriate. Avoid transition mush. For each scene inspect the start, middle and end before describing movement.

**Pass 2 · Label.** Group consecutive scenes into named sequences by the story job and the subject or feature. Name a sequence for what the audience learns. Keep that name across closeups, titles and alternate angles serving the same purpose. A new viewpoint alone does not start a sequence. Separate different features even if they share a role. Count distinct feature names, not shots. For each scene choose one primary role. Hook earns attention. Problem establishes friction. Product intro identifies the product. Feature reveal explains a particular capability, including its demo. Demo shows general use or a tour. Social proof presents customer evidence. Pricing explains price or plan. CTA invites a next action, including an actionable destination. Group a closing product name plus a shipping or availability announcement as a soft CTA and mark it implicit in limitations. A logo alone is never a CTA. Outro closes on the brand or closing line. Other covers anything genuinely outside those jobs. Do not force a problem, demo or CTA. A purely illustrative film may reach its end without showing a product interface. Record first recognizable brand, first identifiable product (name, unmistakable UI, packaging or explicit reveal) and first working UI separately. A visual teaser can still be a Hook until the capability is identifiable. Label a headline naming a specific functional benefit and its supporting views as one Feature reveal. Do not infer product exposure from a brand logo alone. Keep unavailable measurements null.

**Pass 3 · Annotate.** Use one or two concrete sentences per scene. Describe subject and framing, what changes, and where it lands. Tell camera movement apart from object animation and focus. A tilted screen can have a static camera. Describe entry transition from the preceding scene, including the visual bridge when specific. Use technique labels only with visible evidence. Examples of visible techniques include Kinetic type, 3D mockup, Cursor demo, UI zoom, Split screen, Particles, Parallax, Masking, Morph, Light sweep and Speed ramp. Add a material-specific device like cel animation or rack focus when useful. Name the visible medium without inventing production software. Read meaningful visible copy exactly, excluding incidental illegible labels and private data. Mark uncertain readings in limitations. Distinguish spoken content from visible copy. Summarize voiceover, note audible cues and synchronization. Never transcribe long scripts. A few timed events within a scene should identify important actions or changes of state. Use the first verified frame of the action, with approximate timing disclosed where needed.

**Pass 4 · Synthesize.** Write a concise overview of the progression, visual signature and change in pacing. Explain palette, typography, composition, motion and sound using specific moments. Identify one transferable technique with a concrete way to execute an original variation. Estimate the assets or production work a similar idea requires. Do not invent budgets, software, engagement, music BPM, a studio credit or performance. No universal scene duration. The editor's test is whether the viewer can find the moment and see why the observation is true.

## study.json

One JSON object, UTF-8. The following tiny example shows field shapes. Replace all values. Include at least one scene per sequence. Each array row inside scenes has exactly eleven fields, in order.

~~~json
{
 "title":"Order tracking", "brand":"Example",
 "summary":"A change of scale connects the order to its destination.",
 "style":"A single amber highlight travels across a monochrome interface.",
 "sound":"Dry click on the confirmation, then a sustained chord.",
 "voiceover":"No",
 "takeaway":"Carry one accent colour from a selected row into the corresponding map pin.",
 "production":"Original interface artwork, map drawing and two sound cues.",
 "limitations":"The map entry is an editorial boundary in a continuous move.",
 "first":{"brand":null,"product":0,"ui":0},
 "events":[[12,"Text","Order ID becomes legible"],[64,"Action","Map pin settles"]],
 "scenes":[
 [0,24,"Find an order","Feature reveal","Tracking","UI","Open","Static",["Cursor demo"],["Track"],"A cursor selects the amber order row."],
 [52,70,"Find an order","Feature reveal","Tracking","UI","Continuous zoom","Push in",["UI zoom"],[],"The selected row expands into a map. The pin lands on the same horizontal axis."]
 ]
}
~~~

Row columns are start frame, keyframe, sequence name, role, feature name or empty string, medium, entry, camera, technique list, on-screen copy list, description. Frame integers start at 0. The renderer derives exclusive ends, durations, exit transitions, sequence totals, CTA timing and metrics. Use a unique sequence name per contiguous group. Use the same feature name across views of one capability. Event triples use frame, type, detail. Types can include Action, Text, Logo, Voice, Music, SFX, Focus or Transition. Cover the film with events where they add detail. When audio is unavailable set voiceover to Unknown and explain. Otherwise use Yes or No. If evidence conflicts, briefly document the distinction in limitations.
