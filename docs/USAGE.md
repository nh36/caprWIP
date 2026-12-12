# Using CAPR

These are some basic instructions for interacting with the CAPR user interface. They are by no means exhaustive, and you may find that some things are unstable or require some more specific sequences of clicks to make sure they work well.

👉 Need the full run/hand-off checklist? See `docs/runbook.md` and the
documentation index in `docs/README.md`.

## Loading your data

If you are loading data for the first time, you will put it into the `data/` directory and should find that it is listed in the "available input sources" dropdown in the upper right corner of the screen. You may need to reload the page if you already have CAPR running. 

If you have an FST that should be generating boards (and it is properly configured, written, and in the `fsts/` directory), then simply click load and you should now have your boards visible. 

If you are starting from a blank FST (or one that generates no boards), loading the data while on the board page may throw an error (and freeze the page). Assuming you have not written an FST, it's best to follow the FST debug workflow below.

### Old English selected context

Before loading the Germanic board in a fresh checkout, build the application
transducers in the backend:

```sh
docker compose exec -T backend python3 tools/build_germanic_models.py
```

Choose **A (Ringe–Taylor)** or **B2 (Dahl–Hogg–Fulk)** in the Old English
model menu, then load the board. A is the interface default. The selector
also controls internal refishing; edited FST text takes precedence when
**Use new FST?** is enabled. **Compare A and B2** compares the installed
networks without compiling editor text. The former compatibility cascade
is [reproducible from its archive](../Germanic/docs/models/sc047/compatibility-archive.md),
not selectable. See the [model guide](../Germanic/docs/models/sc047/README.md)
for build and publication commands.

Reload `germanic-aligned-final.tsv` after adopting the glide/apocope update.
Previously saved boards lack the new `inputContext` metadata and explicitly
use strong-final citation context; reloading attaches the selected weak-final
context for 'you' to both its word and syllable records. Board JSON persistence,
comparison and refishing retain this metadata. It is independent of the
lexical reconstruction, root accent and input stage, and its computational
annotations are not displayed as reconstructed segments.

The native Old English transducer produces orthographic forms, whereas some
TSV IPA fields contain phonetic notation. Context selection does not convert
between these existing representations or add a general prosody editor.

#### Optional unstressed nonfinal lookup

Provision the separate application artifact for A and B2 (or add `--model A`
or `--model B2` for one):

```sh
docker compose exec -T backend python3 tools/build_germanic_models.py --nonfinal
```

Existing board rows and ordinary lookups do not change. An experimental row
can supply `inputContext` on its word and syllable records with `checkpoint:
"SC098"`, `wordStress: "unstressed"` and `phonologicalFinality: "nonfinal"`.
Supply the segmental protoform without any context marker. Missing or stale
optional binaries produce a 503 only when the internal model is asked to
evaluate nonfinal context.

In the Germanic FST editor, select **Include nonfinal FST on load** before
clicking **Load**, or send `"nonfinal": true` to `/get-transducers`.
The default editor text never includes the optional export, even when a
sidecar is provisioned. The editor compiles its own export when the text is
run; it does not need a provisioned sidecar.
For native `flookup` against the optional binary, the upper tape takes one
leading `ᶜ` (e.g. `ᶜízwiz`); the application adds it from metadata and
removes it from inverses. The example result `īei` is a prediction, not an
attestation. Stressed nonfinal context is outside this interface.

## FST debugging workflow

Starting a new FST? Trying to find out why a sound change isn't working like it should be? You can now use the FST editor to do basic FST debugging. 

Starting from a blank FST, open CAPR and switch to the FST editor. Select your data source and click load. The status at the top should show that loading completed, though likely nothing will appear anywhere else. Under the "select languages" dropdown, choose `Debug`. You should now see the doculects from your language displayed, with the `Apply Up` results and word/syllable columns displayed. Nothing is there, of course, as you have yet to write an FST.

To start writing and debugging a new FST, click the "Use new FST?" checkbox at the top and center of the screen. Now click the far left button "Switch FST" and the editor on the left side of the screen will be prepared for your new FST work. Start writing your new transducer, get a minimum sound change and end with the proper `save stack language.bin` format (see existing FSTs for examples), and then click "Go" on the right of the language dropdown. You should now see the word and output of applying the transducer upwards on each given word (or syllable).

Make sure to copy your FST or save/export it. Once you have a starting point, it is probably a good idea to just put it into the FST file in `fsts/` and then reload CAPR and start from there.

## Using the boards

Once you have an FST and want to start working on boards, you will unfortunately run into the fact that the current refishing code is quite broken, especially since CAPR was updated to be more language agnostic. See [#18](https://github.com/knightss27/capr/pull/18) for updates and progress on this front.
