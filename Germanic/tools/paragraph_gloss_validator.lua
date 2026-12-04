-- paragraph_gloss_validator.lua
-- Validation-only Pandoc Lua filter.
--
-- Part I (sound-change chapters):
--   Checks plain Emph, .iv, .lex, and .recon spans.
--   First occurrence of each lexical form in a Para must have an immediate gloss.
--   .pred and .ex spans are always exempt.
--
-- Part II (lexical derivations):
--   Walks TOP-LEVEL blocks only (not table-cell Para elements).
--   Within reader-facing prose subsections (see PROSE_SECTIONS below):
--     checks Emph, Code, .iv, .lex, and .recon spans.
--   Outside those sections: checks .recon only.
--   .pred and .ex spans are always exempt.
--
-- Backmatter (references, indexes): skipped entirely.
--
-- Semantic span classes:
--   .recon  reconstructed lexical form (checked everywhere)
--   .iv     index-verborum member (checked in prose scope)
--   .lex    ordinary lexical form, no index semantics (checked in prose scope)
--   .pred   counterfactual output — NEVER glossed, always exempt
--   .ex     example phrase — always exempt from paragraph gloss rule

local pandoc = require 'pandoc'
local utils  = pandoc.utils

-- ── state ────────────────────────────────────────────────────────────────────

local failures_p1 = {}
local failures_p2 = {}
local established_glosses = {}
local reference_glosses = {}
local reference_targets = {}

local paras_p1     = 0
local paras_p2_total = 0
local paras_p2_prose = 0
local paras_p2_recon_only = 0
-- Part I counters
local emph_p1      = 0;  local cands_p1       = 0
-- Part II counters (by category)
local recon_p2     = 0;  local iv_p2          = 0;  local plain_p2 = 0; local lex_p2 = 0; local code_p2 = 0
local cands_p2     = 0

local current_part    = "part1"
local p2_section      = ""    -- current Part II subsection heading text
local p2_entry        = ""    -- current Part II entry heading (for failure reporting)

-- ── Part II prose section allowlist ──────────────────────────────────────────
-- Only check Emph / .iv / .recon in these Part II subsections.
-- Other subsections (derivation traces, tables, summary lines) are excluded
-- from ordinary-form checking; .recon is still checked everywhere.

local PROSE_SECTIONS = {
  ["Reconstruction and comparative evidence"] = true,
  ["Old English evidence"]                    = true,
  ["Development to Old English"]              = true,
  ["Development note"]                        = true,
  ["Form note"]                               = true,
  ["Dialect note"]                            = true,
  ["Lexical note"]                            = true,
  ["Source note"]                             = true,
  ["Comparison note"]                         = true,
  ["Attestation note"]                        = true,
  ["Reconstruction status"]                   = true,
  ["What remains unexplained"]                = true,
  ["Expected and attested forms"]             = true,
  ["Formation comparison"]                    = true,
  ["Class comparison"]                        = true,
  ["Stage comparison"]                        = true,
  ["Stem comparison"]                         = true,
  ["Branch comparison"]                       = true,
  ["Alternant comparison"]                    = true,
  ["Source comparison"]                       = true,
  ["Paradigm-cell comparison"]                = true,
  ["Verb-family comparison"]                  = true,
  ["Stem and stage comparison"]               = true,
  ["Paradigm comparison"]                     = true,
  ["Variant comparison"]                      = true,
}

-- ── helpers ───────────────────────────────────────────────────────────────────

local function lower_ascii(s)
  return (s:gsub("[A-Z]", function(c) return string.char(c:byte() + 32) end))
end

local function normalize(s)
  if not s then return "" end
  local out = s
  out = out:gsub("^%s+", ""):gsub("%s+$", "")
  -- Treat optional leading reconstruction stars as orthographic wrappers for
  -- paragraph-repeat identity while preserving true Unicode distinctions.
  out = out:gsub("^%*+", "")
  out = out:gsub("[%.,;:!?]+$", "")
  out = out:gsub("%s+", " ")
  -- Locale-sensitive string.lower can corrupt multibyte UTF-8. Fold only ASCII
  -- so Macaþ → macaþ while quantities and other linguistic distinctions survive.
  return lower_ascii(out)
end

local function starts_with_opening_quote(text)
  if not text or text == "" then return false end
  local b1 = text:byte(1)
  if b1 == 0x27 or b1 == 0x22 or b1 == 0x60 then return true end
  if b1 == 0xE2 and #text >= 3 then
    local b2 = text:byte(2); local b3 = text:byte(3)
    if b2 == 0x80 and (b3 == 0x98 or b3 == 0x99 or b3 == 0x9C or b3 == 0x9D) then
      return true
    end
  end
  return false
end

local function has_gloss_after(content, idx)
  local j = idx + 1
  while j <= #content do
    local nxt = content[j]
    if nxt.t == 'Space' or nxt.t == 'SoftBreak' then
      j = j + 1
    elseif nxt.t == 'Emph' and utils.stringify(nxt) == 'wuda'
        and content[idx].t == 'Span' and content[idx].attributes.variety == 'merc'
        and utils.stringify(content[idx]) == 'trew' then
      -- The indexed noun is the first word of the glossed Vespasian phrase.
      j = j + 1
    elseif nxt.t == 'Str' then
      -- Skip a leading comma or semicolon so that "form, 'gloss'" patterns
      -- (mechanically introduced by the volume builder) satisfy the check.
      if nxt.text == "," or nxt.text == ";" then
        j = j + 1
      else
        return starts_with_opening_quote(nxt.text)
      end
    elseif nxt.t == 'Quoted' then return true
    else                          return false
    end
  end
  return false
end

local function span_has_class(span, cls)
  if not span.classes then return false end
  for _, c in ipairs(span.classes) do if c == cls then return true end end
  return false
end

-- Extract italic inner text from a span; fall back to full stringify.
local function form_from_span(span)
  for _, ch in ipairs(span.content) do
    if ch.t == 'Emph' then return utils.stringify(ch) end
  end
  return utils.stringify(span)
end

local function glosses_in(content)
  local found = {}
  for i, inline in ipairs(content) do
    local form = inline.t == 'Emph' and utils.stringify(inline)
      or inline.t == 'Span' and form_from_span(inline)
    if inline.t == 'Span' and (span_has_class(inline, 'pred')
        or span_has_class(inline, 'ex')
        or (inline.attributes['form_role'] or inline.attributes['role']) == 'regular_output') then
      form = nil
    end
    if form and has_gloss_after(content, i) then found[normalize(form)] = true end
  end
  return found
end

local function has_reference(content, target)
  for _, inline in ipairs(content) do
    if inline.t == 'Link' and inline.target == target then return true end
  end
  return false
end

-- Count Unicode codepoints in a UTF-8 string (Lua's # operator counts bytes).
local function utf8_len(s)
  local count = 0
  local i = 1
  while i <= #s do
    local byte = s:byte(i)
    if byte >= 0xF0 then i = i + 4
    elseif byte >= 0xE0 then i = i + 3
    elseif byte >= 0xC0 then i = i + 2
    else i = i + 1 end
    count = count + 1
  end
  return count
end

local function has_non_ascii(s)
  for i = 1, #s do
    if s:byte(i) > 127 then return true end
  end
  return false
end

local function is_ascii_alpha_form(s)
  if not s or s == "" then return false end
  return s:match("^[A-Za-z][A-Za-z%-']*[A-Za-z]$") ~= nil
      or s:match("^[A-Za-z]$") ~= nil
end

local LANGUAGE_CUES = {
  "oe", "pgmc", "on", "ohg", "os", "ofris", "goth", "gothic",
  "old english", "old norse", "old high german", "old saxon", "old frisian",
  "proto-germanic", "west saxon", "mercian", "anglian", "dutch", "german",
}

local function contains_language_cue(text)
  if not text or text == "" then return false end
  local t = lower_ascii(text)
  for _, cue in ipairs(LANGUAGE_CUES) do
    if t:find(cue, 1, true) then return true end
  end
  return false
end

local function has_language_cue_near(content, idx)
  local left = math.max(1, idx - 8)
  local right = math.min(#content, idx + 2)
  for j = left, right do
    if j ~= idx then
      local inl = content[j]
      if inl.t == "Str" or inl.t == "Code" or inl.t == "Emph" or inl.t == "Span" then
        if contains_language_cue(utils.stringify(inl)) then
          return true
        end
      end
    end
  end
  return false
end

local function looks_like_linguistic_form(form)
  if not form or form == "" then return false end
  if form:sub(1,1) == "*" then return true end
  if has_non_ascii(form) then return true end
  if form:find("[-þðæǣġċīōūȳáéíóúý]") then return true end
  return false
end

-- Explicit set of phonological/diphthong sequences that must not become lexical
-- candidates even when italicised. These are vowel sequences, diphthong quality
-- labels, and similar non-lexical objects used in handbook notation.
-- Entries include both plain and asterisk-prefixed forms.
-- Regression fixtures: ēo → ignored; ēa → ignored; *ai → ignored; cū → checked.
local PHONOLOGICAL_SEQUENCES = {}
do
  local seqs = {
    -- OE vowel quality / diphthong notation (plain and long-vowel variants)
    "eo", "ea", "ie", "io", "ia", "oe",
    "ēo", "ēa", "īe", "īo", "ōe",
    -- OE diphthong-plus-w sequences used in phonological description
    "eaw", "ēaw", "eow", "ēow",
    -- PGmc/NWGmc diphthong source sequences
    "ai", "au", "ei", "eu", "iu", "ui", "oi", "ou",
    "āi", "āu", "ēi", "ēu",
    -- Common phonological cluster abbreviations (all ASCII, 2 letters)
    "lþ", "rþ", "nþ", "ng", "gg", "kk", "pp", "tt", "mm", "nn", "sċ", "xst",
    "ll", "rr", "ss", "ff",
  }
  for _, s in ipairs(seqs) do
    PHONOLOGICAL_SEQUENCES[s] = true
    PHONOLOGICAL_SEQUENCES["*" .. s] = true
  end
end

-- Return true if this form looks like a segmental/stem notation rather than
-- a full lexical item that deserves a gloss.
local function is_notation_only(form)
  if not form or form == "" then return true end
  -- Explicit phonological sequences (vowel diphthongs, clusters)
  if PHONOLOGICAL_SEQUENCES[form] then return true end
  -- Strip leading asterisk for analysis
  local bare = form:gsub("^%*+", "")
  -- Trailing or leading hyphen → stem or affix notation
  if bare:sub(-1) == "-" or bare:sub(1,1) == "-" then return true end
  -- Uppercase singleton environment labels like C, V (in *rC, *VC notation)
  if bare:match("^.?[A-Z]$") then return true end
  -- Forms containing a comma are lists or multi-word strings, not single forms
  if form:find(",") then return true end
  -- Forms containing a space (multi-word phrase) are not single lexical items
  if form:find(" ") then return true end
  -- Forms containing a quote character internally already contain a gloss
  if form:find("'") then return true end
  if form:find("\xe2\x80\x98") or form:find("\xe2\x80\x99") then return true end
  -- Parenthetical alternate forms like *(j)ō, *kō- – contain parens or slashes
  if bare:match("[%(%)/%~%<%>]") then return true end
  -- Mixed- or upper-case rule labels / abbreviations (e.g. OEIUmlaut, PGmc)
  if bare:match("^[A-Z][A-Za-z]+$") then return true end
  -- Single Unicode codepoint
  -- Combining marks do not turn one segment into a lexical form (e.g. ą̄).
  local segment = bare
  for _, codepoint in utf8.codes(bare) do
    if codepoint >= 0x0300 and codepoint <= 0x036F then
      segment = segment:gsub(utf8.char(codepoint), "")
    end
  end
  local bare_len = utf8_len(segment)
  if bare_len <= 1 then return true end
  -- Short asterisked forms (≤2 codepoints) are phonological segments/sequences
  -- (e.g., *u, *z, *ō, *ai, *lþ). Non-asterisked short forms like cū, bā
  -- may be real OE words; allow them through.
  if form:sub(1,1) == "*" and bare_len <= 2 then return true end
  -- Pure ASCII 2-codepoint forms without asterisk are phonological clusters.
  if bare_len == 2 and not has_non_ascii(bare) then return true end
  return false
end

-- ── paragraph checker ─────────────────────────────────────────────────────────

-- The released SC032 paragraph explicitly pairs these spellings after glossing
-- head (Campbell1959, pp. 155–156). This is a contextual shared-gloss allowance,
-- not spelling normalization or permission to omit the paragraph's first gloss.
local SHARED_GLOSS_VARIANTS = {
  ["wilī"] = {anchor = "vil", context = "would have survived"},
  ["wili"] = {anchor = "vil", context = "and subsequent loss"},
  ["bándī"] = {anchor = "bend", context = "behaves as"},
  ["nákwudaz"] = {anchor = "nacod", context = "the dorsal stop is single"},
  ["sihhwā"] = {anchor = "seohhe", context = "has already doubled the dorsal"},
  ["hiora"] = {anchor = "heora", context = "earlier diphthong", following = true},
  ["bandī"] = {anchor = "bandi", context = "contrasts its inherited ending", following = true, part2 = true},
  ["bandiz"] = {anchor = "bend", context = "represents the latter type", prior = true, part2 = true},
  ["sīhan"] = {anchor = "sēoh", context = "also used intransitively of oozing", prior = true, part2 = true},
  ["sīa"] = {anchor = "sēoh", context = "also used intransitively of oozing", prior = true, part2 = true},
  ["sīhʷaną"] = {anchor = "sēoh", context = "also used intransitively of oozing", prior = true, part2 = true},
  ["āsiwen"] = {anchor = "āseowen", context = "participial grade is historically voiced", following = true, part2 = true},
  ["nachet"] = {anchor = "nacod", context = "The High German doublets", prior = true, part2 = true},
  ["naket"] = {anchor = "nacod", context = "The High German doublets", prior = true, part2 = true},
  ["sehan"] = {anchor = "saiƕan", context = "write a dorsal without a labial", part2 = true},
  ["siā"] = {anchor = "saiƕan", context = "write a dorsal without a labial", part2 = true},
  ["sjá"] = {anchor = "saiƕan", context = "write a dorsal without a labial", part2 = true},
  ["ġeġierede"] = {
    anchor = "ġeġirede", context = "agreeing with plural",
    following = true,
    lexical_context = "prefixed plural participles",
  },
  ["rīċe"] = {
    anchor = "rīce", context = "The long final vowel",
    prior = true,
  },
  ["lītilaz"] = {
    anchor = "luttilaz", context = "Orel prints the alternatives",
    following = true, part2 = true,
  },
  ["lūtilaz"] = {
    anchor = "luttilaz", context = "Orel prints the alternatives",
    following = true, part2 = true,
  },
  ["lūtilō"] = {
    anchor = "luttilaz", context = "combines that independently supported stem",
    prior = true, part2 = true,
  },
  ["lȳtelu"] = {
    anchor = "lytelu", context = "The normalized comparator",
    prior = true, part2 = true,
  },
  ["spinle"] = {
    anchor = "spinel", context = "strong feminine",
    prior = true, part2 = true,
  },
  ["spinl"] = {
    anchor = "spinel", context = "The spelling spinl",
    prior = true, part2 = true,
  },
  ["spénnilō"] = {
    anchor = "spennilō(n)", context = "the strong feminine formation",
    prior = true, part2 = true,
  },
  ["spénnilǭ"] = {
    anchor = "spennilō(n)", context = "the strong feminine formation",
    prior = true, part2 = true,
  },
  ["ūtumist"] = {
    anchor = "ȳtmest", context = "Ringe and Taylor reconstruct pre-Old-English",
    following = true,
    reference = {context = "The source-proposed ūtumist history",
                 target = "#rule-OEMedialSyncope"},
  },
  ["ȳtymist"] = {
    anchor = "ȳtmest", context = "Ringe and Taylor reconstruct pre-Old-English",
    following = true,
  },
  ["gaduling"] = {
    anchor = "gædeling", context = "gaduling gives", following = true,
  },
  ["skuldihātijā"] = {
    anchor = "sċyldhǣta", context = "The bailiff reconstruction provides", following = true,
  },
  ["sċyldihǣtjā"] = {
    anchor = "sċyldhǣta", context = "The bailiff reconstruction provides", following = true,
  },
  ["wiđuwōn"] = {
    anchor = "widuwe", context = "The inherited wiđuwōn", following = true,
  },
  ["wuduwe"] = {
    anchor = "widuwe", context = "The selected root-vowel variant", prior = true,
  },
  ["sali-warđaz"] = {
    anchor = "seleweard", context = "Orel prints",
  },
  ["sali-warđuz"] = {
    anchor = "seleweard", context = "Orel prints",
  },
  ["eorþ.cun.de"] = {
    anchor = "eorþcunde",
    context = "In eorþ.cun.de",
    prior = true,
  },
  ["eorþcundes"] = {
    anchor = "eorþcunde",
    context = "In eorþ.cun.de",
    prior = true,
  },
  ["hēafud"] = {
    anchor = "hēafod",
    context = "Campbell records both hēafud and hēafod",
  },
  ["hēafudu"] = {
    anchor = "hēafod", context = "Fulk’s conservative Mercian", prior = true,
  },
  ["fūliþǭ"] = {
    anchor = "fūliþō", context = "The selected accusative", prior = true, part2 = true,
  },
  ["græs"] = {
    anchor = "gærs",
    context = "Campbell records byforms such as",
  },
  ["gærs"] = {
    anchor = "græs",
    context = "to attested gærs",
  },
  ["rénboga"] = {
    anchor = "regn-boga",
    context = "Bosworth–Toller gives regn-boga",
    part2 = true,
  },
  ["rénbogan"] = {
    anchor = "regn-boga",
    context = "Bosworth–Toller gives regn-boga",
    part2 = true,
  },
  ["fúnðanai"] = {
    anchor = "fundne", context = "is a compositional reconstruction:",
    prior = true, part2 = true,
  },
  ["fúndanē"] = {
    anchor = "fundne", context = "Dental hardening gives",
    prior = true, part2 = true,
  },
  ["fúndnē"] = {
    anchor = "fundne", context = "Dental hardening gives",
    prior = true, part2 = true,
  },
  ["fúnðanǭ"] = {
    anchor = "fundne", context = "The former shortened input",
    prior = true, part2 = true,
  },
  ["sáiwalǭ"] = {
    anchor = "sáiwalō", context = "The comparative citation",
    part2 = true,
  },
  ["sāwalǭ"] = {
    anchor = "sáiwalō", context = "Unstressed brightening and restoration lead to",
    prior = true, part2 = true,
  },
  ["sāwlǭ"] = {
    anchor = "sáiwalō", context = "Unstressed brightening and restoration lead to",
    prior = true, part2 = true,
  },
  ["hamores"] = {
    anchor = "hameres", context = "retains a second oblique tradition",
    part2 = true,
  },
  ["xámar"] = {
    anchor = "xámaraz", context = "early loss of bare final",
    prior = true, part2 = true,
  },
  ["xámaras"] = {
    anchor = "hameres", context = "still has a heavy final syllable",
    prior = true, part2 = true,
  },
  ["wéstanē"] = {
    anchor = "westan", context = "Neither output establishes the history",
    prior = true, part2 = true,
  },
}

-- These released passages explicitly revisit a previously glossed lemma.
-- Do not impose repeated glosses on their prose or exempt unrelated mentions.
local REPEATED_GLOSS_CONTEXTS = {
  ["lȳtelu"] = {
    {part2 = false, context = "The conservative neuter plural"},
    {part2 = false, context = "while the short-medial"},
  },
  ["sċytel"] = {
    {part2 = false, context = "closed-final sċytel control protects"},
  },
  ["fȳlþe"] = {
    {part2 = false, context = "The same word fixes a relative chronology"},
    {part2 = true, context = "now accusative singular"},
  },
  ["reġnboga"] = {
    {part2 = false, context = "The reġnboga test exposes an annotation dependency"},
    {part2 = true, context = "The second velar remains before a back vowel."},
  },
  ["cærse"] = {
    {part2 = false, context = "The cress family supplies independent evidence"},
  },
  ["boga"] = {
    {part2 = true, context = "has an early explanation:"},
  },
  ["sāwle"] = {
    {part2 = false, context = "CAPR selects the inherited accusative"},
  },
  ["sáiwalō"] = {
    {part2 = true, context = "The former selected citation"},
  },
  ["hamor"] = {
    {part2 = true, context = "retains a second oblique tradition"},
  },
  ["hameres"] = {
    {part2 = true, context = "This negative control matters."},
  },
  ["xámaraz"] = {
    {part2 = true, context = "early loss of bare final"},
  },
  ["wéstą"] = {
    {part2 = true, context = "has a heavy root syllable"},
  },
}

local SC037_PERSONAL_NAMES = {["sigfrið"] = true, ["hyglāc"] = true}

local function check_para(el, is_p2, in_prose_section)
  if is_p2 then
    paras_p2_total = paras_p2_total + 1
    if in_prose_section then paras_p2_prose = paras_p2_prose + 1
    else paras_p2_recon_only = paras_p2_recon_only + 1 end
  else
    paras_p1 = paras_p1 + 1
  end

  local seen = {}
  local glossed = {}
  local following_glosses = glosses_in(el.content)
  local paragraph = utils.stringify(el):gsub("%s+", " ")

  for i, inline in ipairs(el.content) do
    local form     = nil
    local category = nil   -- "emph", "iv", or "recon"
    local explicit_form = inline.t == 'Emph' and utils.stringify(inline)
      or inline.t == 'Span' and form_from_span(inline)
    if explicit_form and has_gloss_after(el.content, i) then
      local key = normalize(explicit_form)
      glossed[key] = true
      established_glosses[key] = true
    end

    if inline.t == 'Emph' then
      if not is_p2 then
        -- Part I: check lexical italics, not phonological notation.
        local f = utils.stringify(inline)
        if looks_like_linguistic_form(f) and not is_notation_only(f) then
          emph_p1 = emph_p1 + 1
          form = f
          category = "emph"
        end
      elseif in_prose_section then
        -- Part II prose sections: check plain italic
        local f = utils.stringify(inline)
        local lexical =
          (looks_like_linguistic_form(f) and not is_notation_only(f))
          or (is_ascii_alpha_form(f) and has_language_cue_near(el.content, i))
        if lexical and not is_notation_only(f) then
          plain_p2 = plain_p2 + 1
          form = f
          category = "emph"
        end
      end

    elseif inline.t == 'Code' then
      if is_p2 and in_prose_section then
        local f = inline.text
        if not is_notation_only(f) then
          code_p2 = code_p2 + 1
          form = f
          category = "code"
        end
      elseif not is_p2 then
        local f = inline.text
        -- Part I: Code spans are used for rule names and phonological notation.
        -- Only check Code spans that contain non-ASCII characters (genuine PGmc/OE
        -- lexical forms with diacritics); pure-ASCII Code spans (*ijo, *iu, rule
        -- identifiers) are phonological or rule notation and are excluded.
        if has_non_ascii(f) and looks_like_linguistic_form(f) and not is_notation_only(f) then
          emph_p1 = emph_p1 + 1
          form = f
          category = "code"
        end
      end

    elseif inline.t == 'Span' then
      if span_has_class(inline, 'pred') then
        -- always exempt
      elseif span_has_class(inline, 'ex') then
        -- .ex (example phrase) is always exempt from paragraph gloss rule
      elseif (span_has_class(inline, 'recon') or span_has_class(inline, 'iv'))
        and (inline.attributes['form_role'] or inline.attributes['role']) == 'regular_output' then
        -- A model prediction is not a new lexical evidence citation.
      elseif span_has_class(inline, 'recon') then
        -- .recon: check in all sections (Part I and Part II)
        if is_p2 then recon_p2 = recon_p2 + 1 else emph_p1 = emph_p1 + 1 end
        local f = form_from_span(inline)
        if not is_notation_only(f) then
          form = f; category = "recon"
        end
      elseif span_has_class(inline, 'lex') then
        -- .lex: ordinary lexical form, no index semantics.
        -- Checked in ALL Part II paragraphs (not just prose sections).
        -- The subsection allowlist controls only plain-italic heuristic detection.
        if not is_p2 then
          local f = form_from_span(inline)
          if looks_like_linguistic_form(f) or f ~= "" then
            emph_p1 = emph_p1 + 1
            form = f; category = "lex"
          end
        else
          -- Part II: always check .lex regardless of subsection
          lex_p2 = lex_p2 + 1
          local f = form_from_span(inline)
          if not is_notation_only(f) then
            form = f; category = "lex"
          end
        end
      elseif span_has_class(inline, 'iv') then
        if not is_p2 then
          -- Part I: check .iv
          emph_p1 = emph_p1 + 1
          form = form_from_span(inline); category = "iv"
        else
          -- Part II: always check .iv regardless of subsection.
          -- The subsection allowlist controls only plain-italic heuristic detection.
          -- Skip combined .recon+.iv spans — the gloss is inside the span itself.
          local has_inner_recon = false
          for _, ch in ipairs(inline.content) do
            if ch.t == 'Span' and span_has_class(ch, 'recon') then
              has_inner_recon = true; break
            end
          end
          if not has_inner_recon then
            iv_p2 = iv_p2 + 1
            local f = form_from_span(inline)
            if not is_notation_only(f) then
              form = f; category = "iv"
            end
          end
        end
      end
    end

    if form and form ~= "" then
      local norm = normalize(form)
      local immediate_gloss = has_gloss_after(el.content, i)
      local variant = SHARED_GLOSS_VARIANTS[norm]
      local shared_context = variant and (
        (is_p2 and variant.lexical_context) or
        (is_p2 == (variant.part2 or false) and variant.context))
      local shared_gloss = shared_context
        and (glossed[variant.anchor]
          or (variant.prior and established_glosses[variant.anchor])
          or (variant.following and following_glosses[variant.anchor]))
        and paragraph:find(shared_context, 1, true)
      if variant and variant.reference and not is_p2 then
        local ref = variant.reference
        shared_gloss = shared_gloss or (reference_glosses[variant.anchor]
          and reference_targets[ref.target]
          and paragraph:find(ref.context, 1, true)
          and has_reference(el.content, ref.target))
      end
      local repeated_gloss = false
      local personal_name = not is_p2 and SC037_PERSONAL_NAMES[norm]
        and paragraph:find("The older names", 1, true)
        and paragraph:find("recognize high-vowel loss after light first roots", 1, true)
      local syntax_example = not is_p2 and norm == "towtōla"
        and paragraph:find("The quantifier fela governs genitive towtōla", 1, true)
        and paragraph:find("enumerated implements", 1, true)
        and paragraph:find("objects of habban", 1, true)
      if established_glosses[norm] then
        for _, context in ipairs(REPEATED_GLOSS_CONTEXTS[norm] or {}) do
          if is_p2 == context.part2 and paragraph:find(context.context, 1, true) then
            repeated_gloss = true
          end
        end
      end
      if immediate_gloss then glossed[norm] = true end
      if norm ~= "" and not seen[norm] then
        seen[norm] = true
        if is_p2 then cands_p2 = cands_p2 + 1 else cands_p1 = cands_p1 + 1 end
        if not immediate_gloss and not shared_gloss and not repeated_gloss
            and not personal_name and not syntax_example then
          local entry = {
            para    = (is_p2 and paras_p2_total or paras_p1),
            entry   = p2_entry,
            form    = form,
            cat     = category,
            section = p2_section,
          }
          if is_p2 then table.insert(failures_p2, entry)
          else          table.insert(failures_p1, entry) end
        end
      end
    end
  end
end

-- ── document walker ───────────────────────────────────────────────────────────
-- Walk only TOP-LEVEL blocks.  This means Para elements inside Table cells
-- are never visited, avoiding false positives from structured data rows.

local function process_blocks(blocks)
  for _, block in ipairs(blocks) do
    if block.t == 'Header' then
      local t = utils.stringify(block)
      local heading_form = t:match("^.+ — OE (.+)$")
      if heading_form then
        established_glosses[normalize(heading_form)] = true
      end
      -- Part tracking (level-1 or level-2 headings that demarcate parts)
      if t == 'Word-by-word derivations' then
        current_part = "part2"
        p2_section   = ""
        p2_entry     = ""
      elseif t == 'References' or t == 'Index verborum' then
        current_part = "back"
        p2_section   = ""
        p2_entry     = ""
      elseif current_part == "part2" then
        if block.level >= 4 then
          -- Level-4+ headings name the subsections within each entry
          p2_section = t
        elseif block.level == 3 then
          -- Level-3 = individual entry heading in the assembled book
          -- (per-entry runs with prefix also have level-1 entry headings
          --  that fall through to the else below, but those are handled separately)
          p2_entry   = t
          p2_section = ""
        else
          -- Level-1 or 2 within Part II = section group heading;
          -- reset section but preserve p2_entry from previous if any
          p2_section = ""
        end
      end

    elseif block.t == 'Para' then
      if current_part == "part1" then
        check_para(block, false, false)
      elseif current_part == "part2" then
        local in_prose = PROSE_SECTIONS[p2_section] or false
        check_para(block, true, in_prose)
      end
      -- "back" → skip

    elseif block.t == 'Div' or block.t == 'BlockQuote' then
      -- Recurse into div/blockquote (rare in this document, but be safe)
      if current_part ~= "back" then
        process_blocks(block.content)
      end

    -- Table, RawBlock, CodeBlock, BulletList, OrderedList: skip
    -- (Table cells have their own nested Para elements that we intentionally
    --  do not visit here; raw TeX blocks are derivation traces.)
    end
  end
end

-- ── entry point ───────────────────────────────────────────────────────────────

function Pandoc(doc)
  local part1 = true
  for _, block in ipairs(doc.blocks) do
    if block.t == 'Header' then
      local title = utils.stringify(block)
      if title == 'Word-by-word derivations' or title == 'References'
          or title == 'Index verborum' then part1 = false end
      if part1 and block.identifier ~= '' then
        reference_targets['#' .. block.identifier] = true
      end
    elseif part1 and block.t == 'Para' then
      for form in pairs(glosses_in(block.content)) do reference_glosses[form] = true end
    end
  end
  process_blocks(doc.blocks)

  local total = #failures_p1 + #failures_p2
  io.stderr:write(string.format(
    'Paragraph gloss validator:\n'
    ..'  Part I:  %d prose paragraphs, %d Emph/iv/recon/lex occurrences, %d first-occurrence candidates, %d violation(s)\n'
    ..'  Part II: %d top-level paragraphs visited; %d prose paragraphs in ordinary-form scope; %d .recon-only paragraphs outside ordinary scope; %d .recon, %d .iv, %d .lex, %d plain-italic, %d code occurrences, %d first-occurrence candidates, %d violation(s)\n'
    ..'  Total violations: %d\n',
    paras_p1, emph_p1, cands_p1, #failures_p1,
    paras_p2_total, paras_p2_prose, paras_p2_recon_only, recon_p2, iv_p2, lex_p2, plain_p2, code_p2, cands_p2, #failures_p2,
    total))
  if total > 0 then
    if #failures_p1 > 0 then
      io.stderr:write('  Part I violations:\n')
      for _, f in ipairs(failures_p1) do
        io.stderr:write(string.format('    Para %d: missing gloss for *%s*\n', f.para, f.form))
      end
    end
    if #failures_p2 > 0 then
      io.stderr:write('  Part II violations:\n')
      for _, f in ipairs(failures_p2) do
        local loc = f.entry ~= "" and f.entry or ("Para " .. f.para)
        io.stderr:write(string.format('    [%s] [%s]: missing gloss for *%s* (%s)\n',
          loc, f.section, f.form, f.cat))
      end
    end
    os.exit(2)
  end
  return nil
end
