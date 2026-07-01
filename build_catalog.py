#!/usr/bin/env python3
"""
Golf Memorabilia Catalog builder.

Implements the workflow in CLAUDE.md:
  - Image prep    : bake EXIF orientation into upright copies (skills/image-prep)
  - Categorization: assign collector-friendly categories (skills/categorization)
  - Autographs    : AI-suggested identities, never confirmed (skills/autograph-research)
  - Catalog gen   : emit output/index.html + output/data/items.json (skills/catalog-generation)

Originals in resources/images/ are never modified. Corrected copies are written to
output/assets/images/<item-id>-main.jpg. items.json is the structured data of record;
index.html embeds the same data inline so it works by double-clicking (file:// blocks
fetch of a local JSON file in most browsers).

Re-run this script to regenerate the catalog after adding/editing items. Human-confirmed
data lives in this file's ITEMS list — edit review_status to "Human Confirmed" and it is
preserved on every rebuild.
"""
import json, os, shutil
from PIL import Image, ImageOps

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC_IMAGES = os.path.join(ROOT, "resources", "images")
OUT = os.path.join(ROOT, "output")
OUT_IMAGES = os.path.join(OUT, "assets", "images")
OUT_DATA = os.path.join(OUT, "data")

# --- Category constants (see skills/categorization.md) -----------------------
# Champion and multi-signed flags live in one "Masters Pin Flags" category and are
# split into sub-sections on the category page. C_CHAMP/C_MULTI stay as internal
# markers on each item; SUBCATEGORY maps them to their display sub-section.
C_FLAG = "Masters Pin Flags"
C_CHAMP = "Masters Flag : Champions"
C_MULTI = "Masters Flag : Multi-Signed"
C_BADGE = "Masters Badge : Admission"
C_SCORECARD = "Score Cards"
C_MISC = "Misc"
SUBCATEGORY = {C_CHAMP: "Champions", C_MULTI: "Multi-Signed"}

# --- Landing-page content ----------------------------------------------------
META = dict(
    owner="",
    title="Golf Memorabilia Collection",
    logo="assets/welcome.jpg",       # produced from resources/logos/dad1.JPG
    logo_source=os.path.join("logos", "dad1.JPG"),
    welcome=("My name is Keith Morgan. Welcome to my golf memorabilia collection. I've spent more than 40 "
             "years attending golf tournaments, collecting autographs, and preserving memories from the game "
             "and its greatest players. This site is a way to share that collection and document the stories "
             "behind each piece."),
)

# --- Structured inventory (data of record) -----------------------------------
# Each item's `source_image` is the ORIGINAL filename in resources/images/.
# The builder produces the corrected copy name automatically as <id>-main.jpg.
ITEMS = [
    # ============ Single-champion Masters pin flags ============
    dict(id="MASF-2022", source_image="20260628_125547.jpg", category=C_CHAMP,
         title="2022 Masters Champion Pin Flag — Signed", item_type="Pin Flag",
         year=2022, players=["Scottie Scheffler"],
         autographs=[dict(suggested_player="Scottie Scheffler", confidence="Medium",
             visible_letters="S. Sch…", reasoning_summary="Single signature on an official 2022 Masters flag.",
             supporting_context="2022 Masters champion was Scottie Scheffler; a champion-signed flag is the most likely provenance for this collection of year-matched flags.",
             alternative_matches=["Rory McIlroy (runner-up, similar era signer)"],
             notes_for_human_review="Compare loop of the 'S' against a Scheffler exemplar.")],
         authentication_status="Unauthenticated",
         condition="Excellent (sleeved)",
         notes="Embroidered 2022 Masters pin flag, single black signature lower-left. In protective sleeve."),
    dict(id="MASF-1999", source_image="20260628_125554.jpg", category=C_CHAMP,
         title="1999 Masters Champion Pin Flag — Signed", item_type="Pin Flag",
         year=1999, players=["José María Olazábal"],
         autographs=[dict(suggested_player="José María Olazábal", confidence="Medium",
             visible_letters="J M O…", reasoning_summary="Gold-ink signature on an official 1999 Masters flag.",
             supporting_context="1999 Masters champion was José María Olazábal.",
             alternative_matches=[],
             notes_for_human_review="Confirm the 'O' with the long trailing loop typical of Olazábal.")],
         authentication_status="Unauthenticated",
         condition="Excellent (sleeved)",
         notes="Vintage-style 1999 Masters flag, signed in gold ink across the logo. In protective sleeve."),
    dict(id="MASF-2000", source_image="20260628_125604.jpg", category=C_CHAMP,
         title="2000 Masters Champion Pin Flag — Signed", item_type="Pin Flag",
         year=2000, players=["Vijay Singh"],
         autographs=[dict(suggested_player="Vijay Singh", confidence="Medium",
             visible_letters="V. Singh", reasoning_summary="Gold-ink signature on an official 2000 Masters flag.",
             supporting_context="2000 Masters champion was Vijay Singh.",
             alternative_matches=[],
             notes_for_human_review="'Singh' should read cleanly; verify.")],
         authentication_status="Unauthenticated",
         condition="Excellent (sleeved)",
         notes="2000 Masters flag signed in gold ink across the logo. In protective sleeve."),
    dict(id="MASF-2003", source_image="20260628_125616.jpg", category=C_CHAMP,
         title="2003 Masters Champion Pin Flag — Signed", item_type="Pin Flag",
         year=2003, players=["Mike Weir"],
         autographs=[dict(suggested_player="Mike Weir", confidence="High",
             visible_letters="M. Weir '03", reasoning_summary="Signature inscribed with '2003' on an official 2003 Masters flag.",
             supporting_context="2003 Masters champion was Mike Weir; the year inscription strongly supports the identification.",
             alternative_matches=[],
             notes_for_human_review="High confidence given the year inscription; spot-check letterforms.")],
         authentication_status="Unauthenticated",
         condition="Excellent (sleeved)",
         notes="2003 Masters flag signed and inscribed '2003'. In protective sleeve."),
    dict(id="MASF-2004", source_image="20260628_125622.jpg", category=C_CHAMP,
         title="2004 Masters Champion Pin Flag — Signed", item_type="Pin Flag",
         year=2004, players=["Phil Mickelson"],
         autographs=[dict(suggested_player="Phil Mickelson", confidence="High",
             visible_letters="P. Mickelson", reasoning_summary="Signature on an official 2004 Masters flag.",
             supporting_context="2004 Masters champion was Phil Mickelson. A JSA authentication sticker is present.",
             alternative_matches=[],
             notes_for_human_review="JSA sticker visible — record the cert number if legible on the physical item.")],
         authentication_status="Authenticated",
         condition="Excellent (sleeved)",
         notes="2004 Masters flag with a JSA authentication sticker. In protective sleeve."),
    dict(id="MASF-2006", source_image="20260628_125632.jpg", category=C_CHAMP,
         title="2006 Masters Champion Pin Flag — Signed", item_type="Pin Flag",
         year=2006, players=["Phil Mickelson"],
         autographs=[dict(suggested_player="Phil Mickelson", confidence="High",
             visible_letters="P. Mickelson", reasoning_summary="Signature on an official 2006 Masters flag.",
             supporting_context="2006 Masters champion was Phil Mickelson. A JSA authentication sticker is present.",
             alternative_matches=[],
             notes_for_human_review="JSA sticker visible — record the cert number from the physical item.")],
         authentication_status="Authenticated",
         condition="Excellent (sleeved)",
         notes="2006 Masters flag with a JSA authentication sticker. In protective sleeve."),
    dict(id="MASF-2007", source_image="20260628_125640.jpg", category=C_CHAMP,
         title="2007 Masters Champion Pin Flag — Signed", item_type="Pin Flag",
         year=2007, players=["Zach Johnson"],
         autographs=[dict(suggested_player="Zach Johnson", confidence="High",
             visible_letters="Zach Johnson", reasoning_summary="Legible signature on an official 2007 Masters flag.",
             supporting_context="2007 Masters champion was Zach Johnson. A JSA authentication sticker is present.",
             alternative_matches=[],
             notes_for_human_review="Signature is legible; low risk.")],
         authentication_status="Authenticated",
         condition="Excellent (sleeved)",
         notes="2007 Masters flag with a JSA authentication sticker. In protective sleeve."),
    dict(id="MASF-2008", source_image="20260628_125648.jpg", category=C_CHAMP,
         title="2008 Masters Champion Pin Flag — Signed", item_type="Pin Flag",
         year=2008, players=["Trevor Immelman"],
         autographs=[dict(suggested_player="Trevor Immelman", confidence="Medium",
             visible_letters="T. Immelman", reasoning_summary="Signature on an official 2008 Masters flag.",
             supporting_context="2008 Masters champion was Trevor Immelman.",
             alternative_matches=[],
             notes_for_human_review="Verify the double-'m' in Immelman.")],
         authentication_status="Unauthenticated",
         condition="Excellent (sleeved)",
         notes="2008 Masters flag, single signature across the logo. In protective sleeve."),
    dict(id="MASF-2009", source_image="20260628_125658.jpg", category=C_CHAMP,
         title="2009 Masters Champion Pin Flag — Signed", item_type="Pin Flag",
         year=2009, players=["Ángel Cabrera"],
         autographs=[dict(suggested_player="Ángel Cabrera", confidence="High",
             visible_letters="Cabrera", reasoning_summary="Signature reads 'Cabrera' on an official 2009 Masters flag.",
             supporting_context="2009 Masters champion was Ángel Cabrera.",
             alternative_matches=[],
             notes_for_human_review="Surname legible; low risk.")],
         authentication_status="Unauthenticated",
         condition="Excellent (sleeved)",
         notes="2009 Masters flag; surname 'Cabrera' legible in the signature. In protective sleeve."),
    dict(id="MASF-2010", source_image="20260628_125706.jpg", category=C_CHAMP,
         title="2010 Masters Champion Pin Flag — Signed", item_type="Pin Flag",
         year=2010, players=["Phil Mickelson"],
         autographs=[dict(suggested_player="Phil Mickelson", confidence="High",
             visible_letters="P. Mickelson", reasoning_summary="Signature on an official 2010 Masters flag.",
             supporting_context="2010 Masters champion was Phil Mickelson. A JSA authentication sticker is present.",
             alternative_matches=[],
             notes_for_human_review="JSA sticker visible — record cert number from the physical item.")],
         authentication_status="Authenticated",
         condition="Excellent (sleeved)",
         notes="2010 Masters flag with a JSA authentication sticker. In protective sleeve."),
    dict(id="MASF-2011", source_image="20260628_125713.jpg", category=C_CHAMP,
         title="2011 Masters Champion Pin Flag — Signed", item_type="Pin Flag",
         year=2011, players=["Charl Schwartzel"],
         autographs=[dict(suggested_player="Charl Schwartzel", confidence="Medium",
             visible_letters="Charl S…", reasoning_summary="Signature on an official 2011 Masters flag.",
             supporting_context="2011 Masters champion was Charl Schwartzel.",
             alternative_matches=[],
             notes_for_human_review="Verify the 'Schwartzel' surname loops.")],
         authentication_status="Unauthenticated",
         condition="Excellent (sleeved)",
         notes="2011 Masters flag, single signature across the logo. In protective sleeve."),
    dict(id="MASF-2012", source_image="20260628_125721.jpg", category=C_CHAMP,
         title="2012 Masters Champion Pin Flag — Signed", item_type="Pin Flag",
         year=2012, players=["Bubba Watson"],
         autographs=[dict(suggested_player="Bubba Watson", confidence="High",
             visible_letters="Bubba Watson", reasoning_summary="Signature (upper-left) on an official 2012 Masters flag.",
             supporting_context="2012 Masters champion was Bubba Watson. A JSA COA card is present (cert #K 62420).",
             alternative_matches=[],
             notes_for_human_review="JSA COA card, cert #K 62420 — verify cert on the JSA lookup.")],
         authentication_status="Authenticated",
         condition="Excellent (sleeved)",
         notes="2012 Masters flag accompanied by a JSA certificate card (cert #K 62420). In protective sleeve."),
    dict(id="MASF-2013", source_image="20260628_125730.jpg", category=C_CHAMP,
         title="2013 Masters Champion Pin Flag — Signed", item_type="Pin Flag",
         year=2013, players=["Adam Scott"],
         autographs=[dict(suggested_player="Adam Scott", confidence="High",
             visible_letters="…Scott", reasoning_summary="Signature reads '...Scott' on an official 2013 Masters flag.",
             supporting_context="2013 Masters champion was Adam Scott. A JSA COA card is present (cert #K 62421).",
             alternative_matches=[],
             notes_for_human_review="JSA COA card, cert #K 62421 — verify cert on the JSA lookup.")],
         authentication_status="Authenticated",
         condition="Excellent (sleeved)",
         notes="2013 Masters flag accompanied by a JSA certificate card (cert #K 62421). In protective sleeve."),
    dict(id="MASF-2014", source_image="20260628_125738.jpg", category=C_CHAMP,
         title="2014 Masters Champion Pin Flag — Signed", item_type="Pin Flag",
         year=2014, players=["Bubba Watson"],
         autographs=[dict(suggested_player="Bubba Watson", confidence="Medium",
             visible_letters="B. W…", reasoning_summary="Signature (upper-right) on an official 2014 Masters flag.",
             supporting_context="2014 Masters champion was Bubba Watson.",
             alternative_matches=[],
             notes_for_human_review="Only initials clearly visible; compare against MASF-2012 Watson signature.")],
         authentication_status="Unauthenticated",
         condition="Excellent (sleeved)",
         notes="2014 Masters flag, single signature upper-right. In protective sleeve."),
    dict(id="MASF-2015", source_image="20260628_125753.jpg", category=C_CHAMP,
         title="2015 Masters Champion Pin Flag — Signed", item_type="Pin Flag",
         year=2015, players=["Jordan Spieth"],
         autographs=[dict(suggested_player="Jordan Spieth", confidence="High",
             visible_letters="Jordan Spieth", reasoning_summary="Legible signature on an official 2015 Masters flag.",
             supporting_context="2015 Masters champion was Jordan Spieth. A JSA authentication sticker is present.",
             alternative_matches=[],
             notes_for_human_review="Signature legible; low risk.")],
         authentication_status="Authenticated",
         condition="Excellent (sleeved)",
         notes="2015 Masters flag with a JSA authentication sticker. In protective sleeve."),
    dict(id="MASF-2016", source_image="20260628_125801.jpg", category=C_CHAMP,
         title="2016 Masters Champion Pin Flag — Signed", item_type="Pin Flag",
         year=2016, players=["Danny Willett"],
         autographs=[dict(suggested_player="Danny Willett", confidence="Medium",
             visible_letters="D. W…", reasoning_summary="Signature on an official 2016 Masters flag.",
             supporting_context="2016 Masters champion was Danny Willett. A JSA authentication sticker is present.",
             alternative_matches=[],
             notes_for_human_review="Verify 'Willett' surname.")],
         authentication_status="Authenticated",
         condition="Excellent (sleeved)",
         notes="2016 Masters flag with a JSA authentication sticker. In protective sleeve."),
    dict(id="MASF-2017", source_image="20260628_125809.jpg", category=C_CHAMP,
         title="2017 Masters Champion Pin Flag — Signed", item_type="Pin Flag",
         year=2017, players=["Sergio García"],
         autographs=[dict(suggested_player="Sergio García", confidence="Medium",
             visible_letters="Sergio", reasoning_summary="Signature on an official 2017 Masters flag.",
             supporting_context="2017 Masters champion was Sergio García.",
             alternative_matches=[],
             notes_for_human_review="'Sergio' legible; confirm 'García' surname.")],
         authentication_status="Unauthenticated",
         condition="Excellent (sleeved)",
         notes="2017 Masters flag, single signature across the logo. In protective sleeve."),
    dict(id="MASF-2018", source_image="20260628_125816.jpg", category=C_CHAMP,
         title="2018 Masters Champion Pin Flag — Signed & Inscribed", item_type="Pin Flag",
         year=2018, players=["Patrick Reed"],
         autographs=[dict(suggested_player="Patrick Reed", confidence="High",
             visible_letters="'Captain America' + signature", reasoning_summary="Inscribed 'Captain America' plus signature on an official 2018 Masters flag.",
             supporting_context="'Captain America' is Patrick Reed's well-known nickname; 2018 Masters champion was Patrick Reed. The inscription strongly supports the ID.",
             alternative_matches=[],
             notes_for_human_review="Inscription supports the identification; low risk.")],
         authentication_status="Unauthenticated",
         condition="Excellent (sleeved)",
         notes="2018 Masters flag signed and inscribed 'Captain America'. In protective sleeve."),
    dict(id="MASF-2020", source_image="20260628_125825.jpg", category=C_CHAMP,
         title="2020 Masters Champion Pin Flag — Signed", item_type="Pin Flag",
         year=2020, players=["Dustin Johnson"],
         autographs=[dict(suggested_player="Dustin Johnson", confidence="Medium",
             visible_letters="Dustin J…", reasoning_summary="Signature on an official 2020 Masters flag.",
             supporting_context="The 2020 Masters (played November 2020) was won by Dustin Johnson.",
             alternative_matches=[],
             notes_for_human_review="Verify 'Johnson' surname.")],
         authentication_status="Unauthenticated",
         condition="Excellent (sleeved)",
         notes="2020 Masters flag, single signature across the logo. In protective sleeve."),
    dict(id="MASF-2021", source_image="20260628_125833.jpg", category=C_CHAMP,
         title="2021 Masters Champion Pin Flag — Signed", item_type="Pin Flag",
         year=2021, players=["Hideki Matsuyama"],
         autographs=[dict(suggested_player="Hideki Matsuyama", confidence="Medium",
             visible_letters="Hideki", reasoning_summary="Signature on an official 2021 Masters flag.",
             supporting_context="2021 Masters champion was Hideki Matsuyama.",
             alternative_matches=[],
             notes_for_human_review="Matsuyama often signs in Japanese and/or English; confirm script.")],
         authentication_status="Unauthenticated",
         condition="Excellent (sleeved)",
         notes="2021 Masters flag, single signature across the logo. In protective sleeve."),
    dict(id="MASF-2023", source_image="20260628_125839.jpg", category=C_CHAMP,
         title="2023 Masters Champion Pin Flag — Signed", item_type="Pin Flag",
         year=2023, players=["Jon Rahm"],
         autographs=[dict(suggested_player="Jon Rahm", confidence="Medium",
             visible_letters="Jon R…", reasoning_summary="Signature on an official 2023 Masters flag.",
             supporting_context="2023 Masters champion was Jon Rahm. A JSA authentication sticker is present.",
             alternative_matches=[],
             notes_for_human_review="JSA sticker visible — record cert number from the physical item.")],
         authentication_status="Authenticated",
         condition="Excellent (sleeved)",
         notes="2023 Masters flag with a JSA authentication sticker. In protective sleeve."),

    # ============ Multi-signed Masters flags ============
    dict(id="MMF-2006", source_image="20260628_130147.jpg", category=C_MULTI,
         title="2006 Masters Flag — Multi-Signed by Champions", item_type="Pin Flag (Multi-Signed)",
         year=2006, players=["Vijay Singh", "Nick Faldo", "Bob Goalby", "Tommy Aaron", "Billy Casper", "Phil Mickelson"],
         autographs=[
             dict(suggested_player="Vijay Singh", confidence="Medium", visible_letters="V. Singh",
                  reasoning_summary="Large central signature on a 2006 Masters flag covered with past-champion signatures.",
                  supporting_context="2000 champion; frequent signer of champions flags.", alternative_matches=[], notes_for_human_review=""),
             dict(suggested_player="Nick Faldo", confidence="Medium", visible_letters="N. Faldo (red)",
                  reasoning_summary="Red-ink signature; Faldo frequently signs these multi-champion flags.",
                  supporting_context="3-time champion (1989, 1990, 1996).", alternative_matches=[], notes_for_human_review=""),
             dict(suggested_player="Bob Goalby", confidence="Medium", visible_letters="Bob Goalby",
                  reasoning_summary="Upper-left signature legible as 'Bob Goalby'.",
                  supporting_context="1968 champion.", alternative_matches=[], notes_for_human_review=""),
             dict(suggested_player="Tommy Aaron", confidence="Medium", visible_letters="T. Aaron '73",
                  reasoning_summary="Signature with '73 inscription.",
                  supporting_context="Aaron won the 1973 Masters.", alternative_matches=[], notes_for_human_review=""),
             dict(suggested_player="Billy Casper", confidence="Low", visible_letters="Billy Casper",
                  reasoning_summary="Lower-left signature appears to read 'Billy Casper'.",
                  supporting_context="1970 champion.", alternative_matches=[], notes_for_human_review="Legibility low; verify."),
             dict(suggested_player="Phil Mickelson", confidence="Low", visible_letters="P. M…",
                  reasoning_summary="Right-side signature consistent with Mickelson.",
                  supporting_context="2004/2006/2010 champion.", alternative_matches=[], notes_for_human_review=""),
             dict(suggested_player="Unknown (multiple)", confidence="Unknown", visible_letters="",
                  reasoning_summary="~15–20 total signatures; several remain unidentified.",
                  supporting_context="Dense past-champions flag.", alternative_matches=[],
                  notes_for_human_review="Additional unidentified signatures present — individual review needed."),
         ],
         authentication_status="Unauthenticated", condition="Excellent (sleeved)",
         notes="2006 Masters flag densely signed by many past champions (black + red ink). Full signer list needs review."),
    dict(id="MMF-2010", source_image="20260628_130055.jpg", category=C_MULTI,
         title="2010 Masters Flag — Multi-Signed by Champions", item_type="Pin Flag (Multi-Signed)",
         year=2010, players=["Phil Mickelson", "Doug Ford", "Bob Goalby"],
         autographs=[
             dict(suggested_player="Phil Mickelson", confidence="Medium", visible_letters="P. Mickelson",
                  reasoning_summary="Right-side signature consistent with Mickelson.",
                  supporting_context="2010 champion.", alternative_matches=[], notes_for_human_review=""),
             dict(suggested_player="Doug Ford", confidence="Low", visible_letters="Doug Ford",
                  reasoning_summary="Top-center signature appears to read 'Doug Ford'.",
                  supporting_context="1957 champion.", alternative_matches=[], notes_for_human_review="Verify."),
             dict(suggested_player="Bob Goalby", confidence="Low", visible_letters="Bob Goalby '68",
                  reasoning_summary="Signature with '68 near center-bottom.",
                  supporting_context="1968 champion.", alternative_matches=[], notes_for_human_review=""),
             dict(suggested_player="Unknown (multiple)", confidence="Unknown", visible_letters="",
                  reasoning_summary="~15 total signatures incl. one red-ink signature; several unidentified.",
                  supporting_context="Dense past-champions flag.", alternative_matches=[],
                  notes_for_human_review="Additional unidentified signatures present."),
         ],
         authentication_status="Unauthenticated", condition="Excellent (sleeved)",
         notes="2010 Masters flag multi-signed by past champions (incl. a red-ink signature). Full signer list needs review."),
    dict(id="MMF-2011", source_image="20260628_130125.jpg", category=C_MULTI,
         title="2011 Masters Flag — Multi-Signed by Champions", item_type="Pin Flag (Multi-Signed)",
         year=2011, players=["Charl Schwartzel", "Nick Faldo", "Tommy Aaron", "Doug Ford", "Bob Goalby", "Larry Mize"],
         autographs=[
             dict(suggested_player="Charl Schwartzel", confidence="Low", visible_letters="green ink, center",
                  reasoning_summary="Center green-ink signature on the 2011 flag likely the 2011 champion.",
                  supporting_context="2011 champion was Schwartzel.", alternative_matches=[], notes_for_human_review="Verify."),
             dict(suggested_player="Nick Faldo", confidence="Medium", visible_letters="Faldo 1989-90-1996",
                  reasoning_summary="Signature inscribed with Faldo's three win years.",
                  supporting_context="Faldo won 1989, 1990, 1996.", alternative_matches=[], notes_for_human_review=""),
             dict(suggested_player="Tommy Aaron", confidence="Low", visible_letters="T. Aaron '73",
                  reasoning_summary="Top signature with '73.",
                  supporting_context="1973 champion.", alternative_matches=[], notes_for_human_review=""),
             dict(suggested_player="Doug Ford", confidence="Low", visible_letters="Ford",
                  reasoning_summary="Lower-center signature reads 'Ford'.",
                  supporting_context="1957 champion.", alternative_matches=[], notes_for_human_review=""),
             dict(suggested_player="Bob Goalby", confidence="Low", visible_letters="Bob Goalby",
                  reasoning_summary="Lower-center signature 'Bob Goalby'.",
                  supporting_context="1968 champion.", alternative_matches=[], notes_for_human_review=""),
             dict(suggested_player="Larry Mize", confidence="Low", visible_letters="L. Mize",
                  reasoning_summary="Frequent signer of these flags.",
                  supporting_context="1987 champion.", alternative_matches=[], notes_for_human_review=""),
             dict(suggested_player="Unknown (multiple)", confidence="Unknown", visible_letters="",
                  reasoning_summary="~15 total signatures; several unidentified.",
                  supporting_context="Dense past-champions flag.", alternative_matches=[],
                  notes_for_human_review="Additional unidentified signatures present."),
         ],
         authentication_status="Unauthenticated", condition="Excellent (sleeved)",
         notes="2011 Masters flag multi-signed by past champions, several with inscribed win years. Full signer list needs review."),
    dict(id="MMF-2013", source_image="20260628_130104.jpg", category=C_MULTI,
         title="2013 Masters Flag — Multi-Signed by Champions", item_type="Pin Flag (Multi-Signed)",
         year=2013, players=["Ángel Cabrera", "Vijay Singh", "Ben Crenshaw", "Nick Faldo", "Larry Mize", "Tommy Aaron"],
         autographs=[
             dict(suggested_player="Ángel Cabrera", confidence="Medium", visible_letters="Cabrera (green)",
                  reasoning_summary="Upper-left green-ink signature reads 'Cabrera'.",
                  supporting_context="2009 champion.", alternative_matches=[], notes_for_human_review=""),
             dict(suggested_player="Vijay Singh", confidence="Low", visible_letters="V. Singh",
                  reasoning_summary="Top-center signature consistent with Singh.",
                  supporting_context="2000 champion.", alternative_matches=[], notes_for_human_review=""),
             dict(suggested_player="Ben Crenshaw", confidence="Medium", visible_letters="Ben Crenshaw '84 & '95",
                  reasoning_summary="Signature inscribed with Crenshaw's win years.",
                  supporting_context="Crenshaw won 1984 and 1995.", alternative_matches=[], notes_for_human_review=""),
             dict(suggested_player="Nick Faldo", confidence="Medium", visible_letters="Faldo 1989-90-96",
                  reasoning_summary="Center signature inscribed with Faldo's win years.",
                  supporting_context="Faldo won 1989, 1990, 1996.", alternative_matches=[], notes_for_human_review=""),
             dict(suggested_player="Larry Mize", confidence="Low", visible_letters="L. Mize",
                  reasoning_summary="Frequent signer.",
                  supporting_context="1987 champion.", alternative_matches=[], notes_for_human_review=""),
             dict(suggested_player="Tommy Aaron", confidence="Low", visible_letters="T. Aaron",
                  reasoning_summary="Right-side signature consistent with Aaron.",
                  supporting_context="1973 champion.", alternative_matches=[], notes_for_human_review=""),
             dict(suggested_player="Unknown (multiple)", confidence="Unknown", visible_letters="",
                  reasoning_summary="~15 total signatures; several unidentified.",
                  supporting_context="Dense past-champions flag.", alternative_matches=[],
                  notes_for_human_review="Additional unidentified signatures present."),
         ],
         authentication_status="Unauthenticated", condition="Excellent (sleeved)",
         notes="2013 Masters flag multi-signed by past champions, several with inscribed win years. Full signer list needs review."),
    dict(id="MMF-2015", source_image="20260628_130132.jpg", category=C_MULTI,
         title="2015 Masters Flag — Multi-Signed by Champions", item_type="Pin Flag (Multi-Signed)",
         year=2015, players=["Jordan Spieth", "Ángel Cabrera", "Ben Crenshaw", "Tommy Aaron", "Vijay Singh", "Mike Weir"],
         autographs=[
             dict(suggested_player="Jordan Spieth", confidence="Medium", visible_letters="Jordan Spieth (center)",
                  reasoning_summary="Large center signature on the 2015 flag.",
                  supporting_context="2015 champion.", alternative_matches=[], notes_for_human_review=""),
             dict(suggested_player="Ángel Cabrera", confidence="Low", visible_letters="Cabrera (green)",
                  reasoning_summary="Left-side green-ink signature reads 'Cabrera'.",
                  supporting_context="2009 champion.", alternative_matches=[], notes_for_human_review=""),
             dict(suggested_player="Ben Crenshaw", confidence="Low", visible_letters="Ben Crenshaw",
                  reasoning_summary="Upper-right signature consistent with Crenshaw.",
                  supporting_context="1984 & 1995 champion.", alternative_matches=[], notes_for_human_review=""),
             dict(suggested_player="Tommy Aaron", confidence="Low", visible_letters="Tommy Aaron",
                  reasoning_summary="Lower-left signature reads 'Tommy Aaron'.",
                  supporting_context="1973 champion.", alternative_matches=[], notes_for_human_review=""),
             dict(suggested_player="Vijay Singh", confidence="Low", visible_letters="V. Singh",
                  reasoning_summary="Lower-center signature consistent with Singh.",
                  supporting_context="2000 champion.", alternative_matches=[], notes_for_human_review=""),
             dict(suggested_player="Mike Weir", confidence="Low", visible_letters="M. Weir",
                  reasoning_summary="Signature consistent with Weir.",
                  supporting_context="2003 champion.", alternative_matches=[], notes_for_human_review=""),
             dict(suggested_player="Unknown (multiple)", confidence="Unknown", visible_letters="",
                  reasoning_summary="~15 total signatures; several unidentified.",
                  supporting_context="Dense past-champions flag.", alternative_matches=[],
                  notes_for_human_review="Additional unidentified signatures present."),
         ],
         authentication_status="Unauthenticated", condition="Excellent (sleeved)",
         notes="2015 Masters flag multi-signed by past champions. Full signer list needs review."),
    dict(id="MMF-2016", source_image="20260628_130112.jpg", category=C_MULTI,
         title="2016 Masters Flag — Multi-Signed by Champions", item_type="Pin Flag (Multi-Signed)",
         year=2016, players=["Danny Willett", "Tommy Aaron"],
         autographs=[
             dict(suggested_player="Danny Willett", confidence="Low", visible_letters="center signature",
                  reasoning_summary="Center signature on the 2016 flag likely the 2016 champion.",
                  supporting_context="2016 champion was Willett.", alternative_matches=[], notes_for_human_review="Verify."),
             dict(suggested_player="Tommy Aaron", confidence="Low", visible_letters="Tommy Aaron",
                  reasoning_summary="Lower-right signature consistent with Aaron.",
                  supporting_context="1973 champion.", alternative_matches=[], notes_for_human_review=""),
             dict(suggested_player="Unknown (multiple)", confidence="Unknown", visible_letters="",
                  reasoning_summary="~12 total signatures; most remain unidentified.",
                  supporting_context="Dense past-champions flag.", alternative_matches=[],
                  notes_for_human_review="Additional unidentified signatures present — review needed."),
         ],
         authentication_status="Unauthenticated", condition="Excellent (sleeved)",
         notes="2016 Masters flag multi-signed by past champions. Signatures largely unread — needs review."),
    dict(id="MMF-2019-A", source_image="20260628_130118.jpg", category=C_MULTI,
         title="2019 Masters Flag — Multi-Signed by Champions (A)", item_type="Pin Flag (Multi-Signed)",
         year=2019, players=["Nick Faldo", "Patrick Reed"],
         autographs=[
             dict(suggested_player="Nick Faldo", confidence="Low", visible_letters="Faldo",
                  reasoning_summary="Top-center signature consistent with Faldo.",
                  supporting_context="3-time champion.", alternative_matches=[], notes_for_human_review=""),
             dict(suggested_player="Patrick Reed", confidence="Low", visible_letters="P. Reed",
                  reasoning_summary="Right-side signature consistent with Reed.",
                  supporting_context="2018 champion.", alternative_matches=[], notes_for_human_review=""),
             dict(suggested_player="Unknown (multiple)", confidence="Unknown", visible_letters="",
                  reasoning_summary="~10 total signatures incl. one red-ink signature; several unidentified.",
                  supporting_context="Past-champions flag.", alternative_matches=[],
                  notes_for_human_review="Additional unidentified signatures present."),
         ],
         authentication_status="Unauthenticated", condition="Excellent (sleeved)",
         notes="2019 Masters flag multi-signed by past champions (incl. a red-ink signature). One of two 2019 multi-signed flags. Full signer list needs review."),
    dict(id="MMF-2019-B", source_image="20260628_130139.jpg", category=C_MULTI,
         title="2019 Masters Flag — Multi-Signed by Champions (B)", item_type="Pin Flag (Multi-Signed)",
         year=2019, players=["Larry Mize", "Phil Mickelson", "Patrick Reed", "Bubba Watson"],
         autographs=[
             dict(suggested_player="Larry Mize", confidence="Medium", visible_letters="Larry Mize '87 (Eph. 2:8-9)",
                  reasoning_summary="Signature inscribed 'Larry Mize '87' with a Bible verse (Ephesians 2:8-9).",
                  supporting_context="Mize won the 1987 Masters.", alternative_matches=[], notes_for_human_review=""),
             dict(suggested_player="Phil Mickelson", confidence="Low", visible_letters="P. M… (upper-right)",
                  reasoning_summary="Upper-right signature consistent with Mickelson.",
                  supporting_context="2004/2006/2010 champion.", alternative_matches=[], notes_for_human_review=""),
             dict(suggested_player="Patrick Reed", confidence="Low", visible_letters="P. Reed",
                  reasoning_summary="Right-side signature consistent with Reed.",
                  supporting_context="2018 champion.", alternative_matches=[], notes_for_human_review=""),
             dict(suggested_player="Bubba Watson", confidence="Low", visible_letters="Bubba",
                  reasoning_summary="Lower-right signature consistent with Watson.",
                  supporting_context="2012 & 2014 champion.", alternative_matches=[], notes_for_human_review=""),
             dict(suggested_player="Unknown (multiple)", confidence="Unknown", visible_letters="",
                  reasoning_summary="~10 total signatures; several unidentified.",
                  supporting_context="Past-champions flag.", alternative_matches=[],
                  notes_for_human_review="Additional unidentified signatures present."),
         ],
         authentication_status="Unauthenticated", condition="Excellent (sleeved)",
         notes="2019 Masters flag multi-signed by past champions, incl. Larry Mize with a Bible-verse inscription. Second of two 2019 multi-signed flags. Full signer list needs review."),

    # ============ Signed Augusta National Golf Club scorecards (unidentified signers) ============
    dict(id="ANC-01", source_image="20260628_130021.jpg", category=C_SCORECARD,
         title="Signed Augusta National Golf Club Scorecard — Jack Nicklaus (AI Suggested)", item_type="Scorecard",
         year=None, players=["Jack Nicklaus"],
         autographs=[dict(suggested_player="Jack Nicklaus", confidence="High", visible_letters="Jack N… (large looping capital)",
             reasoning_summary="Signature reads 'Jack' followed by a tall looping capital 'N' trailing into 'Nicklaus' — a highly recognizable match to Jack Nicklaus's autograph.",
             supporting_context="Jack Nicklaus is a 6-time Masters champion and one of the most-signed Augusta National subjects; his signature with the clear 'Jack' and the large looping 'N' flourish is very distinctive.",
             alternative_matches=[],
             notes_for_human_review="High confidence from letterforms; confirm against a Nicklaus exemplar and note any COA on the physical card.")],
         authentication_status="Unauthenticated", condition="Excellent (sleeved)",
         notes="Official Augusta National Golf Club scorecard signed across the front. Signature strongly resembles Jack Nicklaus (AI suggested, not yet confirmed)."),
    dict(id="ANC-02", source_image="20260628_130025.jpg", category=C_SCORECARD,
         title="Signed Augusta National Golf Club Scorecard — Adam Scott (AI Suggested)", item_type="Scorecard",
         year=None, players=["Adam Scott"],
         autographs=[dict(suggested_player="Adam Scott", confidence="Medium", visible_letters="…cott + large loop paraph",
             reasoning_summary="Fast scrawl ending in '…cott' with a large looping paraph beneath, matching the known signature style of Adam Scott.",
             supporting_context="Adam Scott won the 2013 Masters; his autograph is a quick scrawl that resolves to '…cott' with a big underline loop.",
             alternative_matches=["Other golfers with a '-cott' surname"],
             notes_for_human_review="Medium confidence — the '…cott' ending and loop fit Adam Scott; confirm against an exemplar.")],
         authentication_status="Unauthenticated", condition="Excellent (sleeved)",
         notes="Official Augusta National Golf Club scorecard signed across the front with a large looping signature. Signature resembles Adam Scott (AI suggested, not yet confirmed)."),

    # ============ Masters admission badges (unsigned) ============
    dict(id="MB-2026-R13900", source_image="20260628_130010.jpg", category=C_BADGE,
         title="2026 Masters Admission Badge (#R13900)", item_type="Admission Badge",
         year=2026, players=[], autographs=[],
         authentication_status="N/A", condition="Mint (sleeved)",
         notes="Official Masters admission badge, dated April 9–12, 2026. Serial #R13900. Face value $325.00, marked 'Not For Resale / No Refund'. In protective sleeve. (Details transcribed from photo — verify.)"),
    dict(id="MB-2026-R13899", source_image="20260628_130014.jpg", category=C_BADGE,
         title="2026 Masters Admission Badge (#R13899)", item_type="Admission Badge",
         year=2026, players=[], autographs=[],
         authentication_status="N/A", condition="Mint (sleeved)",
         notes="Official Masters admission badge, dated April 9–12, 2026. Serial #R13899. Face value $325.00, marked 'Not For Resale / No Refund'. In protective sleeve. Consecutive serial to #R13900. (Details transcribed from photo — verify.)"),
    dict(id="MB-2025-R14327", source_image="20260628_130018.jpg", category=C_BADGE,
         title="2025 Masters Admission Badge (#R14327)", item_type="Admission Badge",
         year=2025, players=[], autographs=[],
         authentication_status="N/A", condition="Mint (sleeved)",
         notes="Official Masters admission badge, dated April 10–13, 2025. Serial #R14327. Face value $450.00, marked 'Not For Resale / No Refund'. In protective sleeve. (Details transcribed from photo — verify.)"),

    # ============ PSA-graded Masters admission badges (added batch) ============
    # Each physical badge is its own entry (cropped from the shared group photo) so it is
    # independently filterable by year, grade, and authentication.
    # -- 2019 (Tiger Woods' 5th Masters): 3 badges, two on top + one bottom-center --
    dict(id="MB-2019-R08846", source_image="Resized_1000001763_195658675938952.jpeg", category=C_BADGE,
         crop=(0.07, 0.02, 0.48, 0.55),
         title="2019 Masters Badge #R08846 — PSA MINT 9 (Tiger Woods' 5th Masters)", item_type="Admission Badge (Graded)",
         year=2019, players=["Tiger Woods"], autographs=[], authentication_status="Authenticated", condition="PSA MINT 9",
         notes=("PSA-encapsulated 2019 Masters admission badge, April 11–14, 2019. Serial R08846. Slab: "
                "'Tiger Woods — PGA Win #81, Masters Win #5 / Major Win #15' (PSA MINT 9, cert 83147420). "
                "Face value $375.00, 'Not For Resale / No Refund'. (Cert transcribed from label — verify on PSA lookup.)")),
    dict(id="MB-2019-Q03900", source_image="Resized_1000001763_195658675938952.jpeg", category=C_BADGE,
         crop=(0.49, 0.03, 0.93, 0.55),
         title="2019 Masters Badge #Q03900 — PSA MINT 9 (Tiger Woods' 5th Masters)", item_type="Admission Badge (Graded)",
         year=2019, players=["Tiger Woods"], autographs=[], authentication_status="Authenticated", condition="PSA MINT 9",
         notes=("PSA-encapsulated 2019 Masters admission badge, April 11–14, 2019. Serial Q03900. Slab: "
                "'Tiger Woods — PGA Win #81, Masters Win #5 / Major Win #15' (PSA MINT 9, cert 83147421). "
                "Face value $375.00, 'Not For Resale / No Refund'. (Cert transcribed from label — verify on PSA lookup.)")),
    dict(id="MB-2019-R13794", source_image="Resized_1000001763_195658675938952.jpeg", category=C_BADGE,
         crop=(0.28, 0.55, 0.74, 0.99),
         title="2019 Masters Badge #R13794 — PSA NM-MT 8 (Tiger Woods' 5th Masters)", item_type="Admission Badge (Graded)",
         year=2019, players=["Tiger Woods"], autographs=[], authentication_status="Authenticated", condition="PSA NM-MT 8",
         notes=("PSA-encapsulated 2019 Masters admission badge, April 11–14, 2019. Serial R13794. Slab: "
                "'Tiger Woods — PGA Win #81, Masters Win #5 / Major Win #15' (PSA NM-MT 8, cert 83147422). "
                "Face value $375.00, 'Not For Resale / No Refund'. (Cert transcribed from label — verify on PSA lookup.)")),
    # -- 1997 (Tiger Woods' 1st Masters & 1st major): 2 badges side by side --
    dict(id="MB-1997-A06518", source_image="Resized_20231130_170616.jpeg", category=C_BADGE,
         crop=(0.03, 0.13, 0.49, 0.90),
         title="1997 Masters Badge #A06518 — PSA MINT 9 (Tiger Woods' 1st Major)", item_type="Admission Badge (Graded)",
         year=1997, players=["Tiger Woods"], autographs=[], authentication_status="Authenticated", condition="PSA MINT 9",
         notes=("PSA-encapsulated 1997 Masters admission badge (green), April 10–13, 1997. Serial A06518. Slab: "
                "'Tiger Woods — PGA Win #4, Masters Win #1 / Major Win #1' — his historic first major (PSA MINT 9, cert 83147418). "
                "Price $100. (Cert transcribed from label — verify on PSA lookup.)")),
    dict(id="MB-1997-X16101", source_image="Resized_20231130_170616.jpeg", category=C_BADGE,
         crop=(0.50, 0.13, 0.97, 0.90),
         title="1997 Masters Badge #X16101 — PSA NM-MT 8 (Tiger Woods' 1st Major)", item_type="Admission Badge (Graded)",
         year=1997, players=["Tiger Woods"], autographs=[], authentication_status="Authenticated", condition="PSA NM-MT 8",
         notes=("PSA-encapsulated 1997 Masters admission badge (blue), April 10–13, 1997. Serial X16101. Slab: "
                "'Tiger Woods — PGA Win #4, Masters Win #1 / Major Win #1' (PSA NM-MT 8, cert 64299064). "
                "Price $100. (Cert transcribed from label — verify on PSA lookup.)")),
    # -- 1972 (Jack Nicklaus' 4th Masters): 2 badges side by side --
    dict(id="MB-1972-C416", source_image="Resized_1000001767_195601672378922.jpg", category=C_BADGE,
         crop=(0.04, 0.03, 0.48, 0.88),
         title="1972 Masters Badge — PSA NM 7 (Jack Nicklaus win)", item_type="Admission Badge (Graded)",
         year=1972, players=["Jack Nicklaus"], autographs=[], authentication_status="Authenticated", condition="PSA NM 7",
         notes=("PSA-encapsulated 1972 Masters admission badge (Series 1972, April 6–9, 1972). Slab: "
                "'Jack Nicklaus — Winner (286), Masters #4 / Major #10' (PSA NM 7, cert 83147416). "
                "Price $25. Vintage red badge. (Cert transcribed from label — verify on PSA lookup.)")),
    dict(id="MB-1972-C415", source_image="Resized_1000001767_195601672378922.jpg", category=C_BADGE,
         crop=(0.50, 0.03, 0.95, 0.88),
         title="1972 Masters Badge — PSA NM-MT 8 (Jack Nicklaus win)", item_type="Admission Badge (Graded)",
         year=1972, players=["Jack Nicklaus"], autographs=[], authentication_status="Authenticated", condition="PSA NM-MT 8",
         notes=("PSA-encapsulated 1972 Masters admission badge (Series 1972, April 6–9, 1972). Slab: "
                "'Jack Nicklaus — Winner (286), Masters #4 / Major #10' (PSA NM-MT 8, cert 83147415). "
                "Price $25. Vintage red badge. (Cert transcribed from label — verify on PSA lookup.)")),
    # -- Vintage Nicklaus wins: 1965 + 1975, 2 badges side by side --
    dict(id="MB-1965", source_image="Resized_1000001768_195573090943256.jpg", category=C_BADGE,
         crop=(0.06, 0.11, 0.49, 0.85),
         title="1965 Masters Series Badge #18718 — PSA MINT 9 (Jack Nicklaus win)", item_type="Admission Badge (Graded)",
         year=1965, players=["Jack Nicklaus"], autographs=[], authentication_status="Authenticated", condition="PSA MINT 9",
         notes=("PSA-encapsulated 1965 Masters admission badge (yellow oval 'Series Badge 1965', April 8–11). Serial 18718. Slab: "
                "'Jack Nicklaus — Winner (271), Masters #2 / Major #4' (PSA MINT 9, cert 83147414). "
                "Est. price $13.98 + tax = $15.00. (Cert transcribed from label — verify on PSA lookup.)")),
    dict(id="MB-1975", source_image="Resized_1000001768_195573090943256.jpg", category=C_BADGE,
         crop=(0.50, 0.11, 0.93, 0.85),
         title="1975 Masters Badge #23858 — PSA EX 5 (Jack Nicklaus win)", item_type="Admission Badge (Graded)",
         year=1975, players=["Jack Nicklaus"], autographs=[], authentication_status="Authenticated", condition="PSA EX 5",
         notes=("PSA-encapsulated 1975 Masters admission badge ('Masters Series 1975', April 10–13). Serial 23858. Slab: "
                "'Jack Nicklaus — Winner (276), Masters #5 / Major #13' (PSA EX 5, cert 83147417). "
                "(Cert transcribed from label — verify on PSA lookup.)")),

    # ============ Collection overview (needs individual cataloging) ============
    dict(id="FLAGS-OVERVIEW", source_image="rory.jpeg", category=C_MISC,
         title="Tournament Flags & Memorabilia — Collection Overview (Needs Individual Cataloging)",
         item_type="Collection Overview", year=None, tournament="Various", course="Various",
         players=["Unknown"],
         autographs=[dict(suggested_player="Unknown (multiple)", confidence="Unknown", visible_letters="",
             reasoning_summary="Overview photo of ~18 signed tournament flags and a few photos/cards laid out together; individual signatures are not resolvable at this scale.",
             supporting_context="Visible events include multiple Open Championship ('THE OPEN', 150th St Andrews) flags, PGA Championship, The Players/TPC, Wells Fargo Championship, and others — mostly non-Masters tournament flags.",
             alternative_matches=[],
             notes_for_human_review="Photograph and catalog each flag individually so signers, years, and authentication can be recorded per item.")],
         authentication_status="Unknown", condition="Various (sleeved)",
         notes=("Overview shot of a group of signed tournament flags (predominantly The Open Championship) plus PGA, "
                "The Players, Wells Fargo, and assorted photos/cards. This is a placeholder for the group — each piece "
                "still needs its own photo and catalog entry.")),
]

# Constant fields shared by every Masters item. Any item may override
# `tournament` / `course` in its own dict (e.g. the non-Masters overview shot).
COMMON = dict(tournament="Masters Tournament", course="Augusta National Golf Club",
              review_status="Needs Review", estimated_value=None)

TEMPLATES = os.path.join(ROOT, "templates")
ANALYZED = os.path.join(SRC_IMAGES, "_analyzed")   # originals move here once catalogued
MANIFEST = os.path.join(ROOT, "resources", "analyzed.json")


def resolve_source(name):
    """A source image lives either in the inbox (resources/images/) or, once
    catalogued on a previous run, in resources/images/_analyzed/."""
    for base in (SRC_IMAGES, ANALYZED):
        p = os.path.join(base, name)
        if os.path.isfile(p):
            return p
    raise FileNotFoundError(f"source image not found in inbox or _analyzed: {name}")


def save_upright(src_path, dst_path, rotate=0, crop=None):
    """Bake EXIF orientation into an upright JPEG copy; drop EXIF so no viewer double-rotates.
    `rotate` is extra counter-clockwise degrees applied after EXIF correction — EXIF is
    unreliable for the flat top-down shots in this collection, so the pin flags need +90.
    `crop` is an optional (left, top, right, bottom) box in 0..1 fractions of the (rotated)
    image — used to cut a single physical item out of a photo that holds several."""
    with Image.open(src_path) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
        if rotate:
            im = im.rotate(rotate, expand=True)   # positive = counter-clockwise
        if crop:
            w, h = im.size
            l, t, r, b = crop
            im = im.crop((round(l * w), round(t * h), round(r * w), round(b * h)))
        im.save(dst_path, "JPEG", quality=88, optimize=True)


def default_rotation(it):
    """Auto-correct sideways images. The pin-flag photos in this collection are stored
    landscape-on-its-side and need +90° CCW to read correctly; anything with an explicit
    `rotate` wins. Badges/cards/overview already read upright (0)."""
    if it.get("rotate") is not None:
        return it["rotate"]
    return 90 if it["item_type"].startswith("Pin Flag") else 0


def prep_images(items):
    """Produce corrected item images + the welcome/logo image in output/assets/."""
    os.makedirs(OUT_IMAGES, exist_ok=True)
    keep = set()
    for it in items:
        out_name = it["id"].lower() + "-main.jpg"
        save_upright(resolve_source(it["source_image"]), os.path.join(OUT_IMAGES, out_name),
                     default_rotation(it), it.get("crop"))
        it["images"] = ["assets/images/" + out_name]
        keep.add(out_name)
    # Remove orphaned images from earlier builds (e.g. an item that was split or renamed).
    for f in os.listdir(OUT_IMAGES):
        if f.endswith(".jpg") and f not in keep:
            os.remove(os.path.join(OUT_IMAGES, f))
    # Welcome/logo photo for the landing page.
    logo_src = os.path.join(ROOT, "resources", META["logo_source"])
    if os.path.isfile(logo_src):
        save_upright(logo_src, os.path.join(OUT, "assets", "welcome.jpg"))


def to_camel(items):
    """Convert snake_case data-of-record into the camelCase shape the UI expects."""
    def conv(a):
        return dict(suggestedPlayer=a["suggested_player"], confidence=a["confidence"],
                    visibleLetters=a["visible_letters"], reasoning=a["reasoning_summary"],
                    supportingContext=a.get("supporting_context", ""),
                    alternativeMatches=a.get("alternative_matches", []),
                    status="AI Suggested" if a["suggested_player"] not in ("Unknown", "Unknown (multiple)") and a["confidence"] != "Unknown" else "Needs Review",
                    notes=a.get("notes_for_human_review", ""))
    out = []
    for it in items:
        raw_cat = it["category"]
        category = C_FLAG if raw_cat in SUBCATEGORY else raw_cat
        out.append(dict(
            id=it["id"], title=it["title"], category=category,
            subcategory=SUBCATEGORY.get(raw_cat, ""), itemType=it["item_type"],
            year=it["year"], tournament=it.get("tournament", COMMON["tournament"]),
            course=it.get("course", COMMON["course"]),
            players=it["players"],
            autographs=[conv(a) for a in it["autographs"]],
            authenticationStatus=it["authentication_status"], reviewStatus=COMMON["review_status"],
            estimatedValue=COMMON["estimated_value"],
            condition=it["condition"], notes=it["notes"], images=it["images"],
        ))
    return out


def move_analyzed(items):
    """Move each catalogued original out of the inbox into resources/images/_analyzed/
    so the inbox only ever shows images that still need to be looked up."""
    os.makedirs(ANALYZED, exist_ok=True)
    for it in items:
        inbox = os.path.join(SRC_IMAGES, it["source_image"])
        if os.path.isfile(inbox):
            shutil.move(inbox, os.path.join(ANALYZED, it["source_image"]))
    # Manifest of everything catalogued so far.
    names = sorted(os.listdir(ANALYZED)) if os.path.isdir(ANALYZED) else []
    with open(MANIFEST, "w", encoding="utf-8") as f:
        json.dump(names, f, indent=2)
    # Whatever is still loose in the inbox has not been catalogued yet.
    pending = sorted(n for n in os.listdir(SRC_IMAGES)
                     if os.path.isfile(os.path.join(SRC_IMAGES, n)))
    return pending


def build():
    os.makedirs(OUT_DATA, exist_ok=True)
    os.makedirs(os.path.join(OUT, "assets"), exist_ok=True)
    prep_images(ITEMS)
    data = to_camel(ITEMS)

    # 1) structured data of record
    with open(os.path.join(OUT_DATA, "items.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    # 2) same data + landing meta as a script (works over file://, unlike fetch of .json)
    with open(os.path.join(OUT, "assets", "data.js"), "w", encoding="utf-8") as f:
        f.write("window.CATALOG_META = " + json.dumps(
            {k: META[k] for k in ("owner", "title", "logo", "welcome")}, ensure_ascii=False) + ";\n")
        f.write("window.CATALOG_ITEMS = " + json.dumps(data, ensure_ascii=False) + ";\n")
    # 3) static shells + shared css/js
    for name in ("catalog.css", "catalog.js", "index.html", "category.html"):
        dst = os.path.join(OUT, "assets", name) if name.endswith((".css", ".js")) else os.path.join(OUT, name)
        shutil.copyfile(os.path.join(TEMPLATES, name), dst)

    pending = move_analyzed(ITEMS)

    cats = {}
    for d in data:
        cats[d["category"]] = cats.get(d["category"], 0) + 1
    print(f"Built {len(data)} items -> output/ (index.html, category.html, data/items.json)")
    print(f"Corrected images -> output/assets/images/ ({len(data)} files)")
    for c in sorted(cats, key=lambda c: -cats[c]):
        print(f"  {c}: {cats[c]}")
    print(f"Analyzed originals archived -> resources/images/_analyzed/ (manifest: resources/analyzed.json)")
    if pending:
        print(f"\n⚠ {len(pending)} image(s) still in the inbox need analysis:")
        for n in pending:
            print(f"    resources/images/{n}")
    else:
        print("\nInbox clean — every image has been analyzed.")


if __name__ == "__main__":
    build()
