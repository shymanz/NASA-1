# Submission package

| File | Where it goes |
|---|---|
| `inverse_theory_paper.pdf` | Zenodo (public preprint with a DOI) |
| `rnaas_echo_search.tex` | Research Notes of the AAS (editor-reviewed note, about 570 words plus one table) |
| `build_pdf.py` | Rebuilds the PDF from `docs/inverse_theory_paper.md` (needs Google Chrome) |

## 1. Zenodo: the full paper

1. Make an account at zenodo.org. Logging in with GitHub works.
2. Choose **New upload**, then add `inverse_theory_paper.pdf`.
3. Fill in the form:
   - **Resource type:** Publication → Preprint
   - **Title:** The Inverse Theory: Black Holes, White Holes, Echoes and Gravity as a Photograph and Its Negative
   - **Creator:** ShyAnn Desilets (add your ORCID if you have one)
   - **Description:** paste the abstract
   - **License:** Creative Commons Attribution 4.0
   - **Related works:** "Is supplemented by" https://github.com/shymanz/NASA-1
4. Choose **Publish**. You'll get a DOI right away. After publishing, you can't change the files; you can only add new versions.

## 2. RNAAS: the echo-search note

1. Get a free ORCID at orcid.org and replace `0000-0000-0000-0000` in the `\author` line. AAS journals ask for one.
2. Compile on Overleaf (overleaf.com, free): **New Project → Upload Project**, upload the `.tex` file, and set the compiler to pdfLaTeX. Overleaf includes the AASTeX class.
3. Read it once more yourself. You need to be able to explain every sentence to the editor.
4. Submit at the AAS journals site (journals.aas.org → Research Notes → Submit). Check the current publication charge there first.
5. The editor may ask for changes. Answer each point in a short reply letter.

## Before you submit

- **Injection test:** the note reports that a fake echo at 10% was recovered and one at 3% was not. The script that ran that test isn't in the repository. Add it, so anyone can repeat the result.
- **Rerun the search** just before submitting, so the table matches the current code: `python3 NASA/space_census.py --echoes`
- Ask someone with a physics background to read the note, if you can. A university gravitational-wave or astronomy group is a good place to ask.
