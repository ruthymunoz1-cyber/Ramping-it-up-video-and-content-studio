# Colorea y aprende español: Animales (test book)

Start-to-finish test of the Studio's book system. Everything here is made by code except the 51 pictures (AI line art + one cover).

| File | What |
|---|---|
| `interior.pdf` | 82 pages, 8.5 x 11 in, ready to upload to KDP |
| `cover.pdf` | Full wrap cover (back + spine + front), 17.435 x 11.25 in |
| `LISTING.md` | Title, description, keywords, categories, KDP settings |
| `pictures/` | 50 adult-style coloring pictures + elegant `cover.jpg` (768 x 1024 each) |
| `pictures-kids/` | The original 15 cute pictures and the bright cartoon cover, saved for the children's edition |
| `branding/` | RAMP Linguistic Society Publishing imprint logos (approved originals) |
| `tools/build_book.py` | Rebuilds both PDFs: `python3 -I tools/build_book.py` |
| `cover-specs.json` | Page count, spine width, cover size |

**Contents:** title, copyright, how-to, 5 chapters (farm, jungle/savanna, forest/mountain, sky/garden, sea/river). Each chapter: word list, 10 coloring pages, word search, crossword (picture → English → Spanish clues, getting harder), and one brain-teaser page (unscramble, "which animal is it?", missing letters, memory study + recall, odd-one-out). Answer key, progress tracker, thank-you/review page.

**Known limits:** pictures are 768 x 1024 and enlarged 2x with sharpening (fine for coloring, a little soft at the edges when printed). Order a KDP proof copy before publishing. Spanish was written to RAE norms with Latin American vocabulary; have a Spanish reader proofread it.
