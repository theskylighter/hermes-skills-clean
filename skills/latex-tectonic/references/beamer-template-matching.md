# Beamer Template Matching Reference

## Template Asset Extraction

When a reference Beamer template (`.tex`) references image assets that are missing from the provided folder:

| Asset | Typical Reference | Generation Method |
|-------|-------------------|-------------------|
| Institute logo | `presentation_assets/mnit.png` | Extract from friend's template folder or `template.zip` |
| Bottom bar | `presentation_assets/bottom_bar.png` | `convert -size 1920x45 xc:'#111C8C' bottom_bar.png` (solid color) or extract from template |
| End page | `presentation_assets/end_page.png` | Extract from template; often a full-slide background image |

**If `template.zip` is provided:** Unzip and copy all assets to `presentation_assets/`.

## MNIT Jaipur Template Colors (from friend's training seminar template)

```latex
\definecolor{mnitblue}{RGB}{17, 28, 140}
\definecolor{mnityellow}{RGB}{246, 180, 14}
\definecolor{softblue}{RGB}{237, 239, 255}
\definecolor{lavender}{RGB}{208, 211, 250}
\definecolor{softgreen}{RGB}{231, 246, 234}
\definecolor{softorange}{RGB}{255, 240, 214}
\definecolor{softred}{RGB}{252, 232, 230}
\definecolor{darkred}{RGB}{176, 48, 36}
\definecolor{darkgreen}{RGB}{46, 125, 50}
\definecolor{labelgold}{RGB}{184, 134, 11}
```

## Font Setup (MNIT Template)

```latex
\usepackage[T1]{fontenc}
\usepackage[scaled=0.92]{helvet}
\renewcommand{\familydefault}{\sfdefault}
```

## Title Page TikZ Template (Must Have `remember picture,overlay`)

```latex
\setbeamertemplate{title page}{
    \vspace*{-0.4cm}
    \begin{center}
        {\fontsize{26}{32}\selectfont \textcolor{mnitblue}{\textbf{Training Seminar}}}\[0.1cm]
        {\fontsize{16}{20}\selectfont \textcolor{mnitblue}{\textbf{for Summer Internship 2026}}}\[0.3cm]
        {\fontsize{12}{14}\selectfont \textcolor{mnitblue}{\textbf{by}}}\[0.05cm]
        {\fontsize{15}{18}\selectfont \textcolor{mnitblue}{\textbf{USER_NAME Singh (YOUR_USERNAME)}}}\[0.1cm]
        {\fontsize{10}{12}\selectfont \textcolor{mnitblue}{\textbf{Indian Oil Corporation Limited (IOCL) \hspace{1.5em} | \hspace{1.5em} Mathura Refinery \hspace{1.5em} | \hspace{1.5em} June--July 2026 (6 weeks)}}}}
    \end{center}
    \begin{tikzpicture}[remember picture,overlay]
        \node[anchor=south, yshift=0.45cm] at (current page.south)
            {\includegraphics[width=\paperwidth, height=4.2cm, keepaspectratio]{presentation_assets/mnit.png}};
        \node[anchor=south, inner sep=0pt, outer sep=0pt] at (current page.south)
            {\includegraphics[width=\paperwidth, height=0.45cm]{presentation_assets/bottom_bar.png}};
        \node[anchor=south east, xshift=-0.1cm,yshift=0.02cm] at (current page.south east)
            {\textcolor{white}{\scriptsize \insertframenumber{}}};
    \end{tikzpicture}
}
```

## Beamer Frame Title Template (Centered, Bold, Blue)

```latex
\newsavebox{\ttlbox}
\setbeamertemplate{frametitle}{%
  \vspace{0mm}%
  \sbox{\ttlbox}{\fontsize{20}{24}\selectfont\bfseries\color{mnitblue}\insertframetitle}%
  \begin{center}%
    \ifdim\wd\ttlbox>\textwidth\resizebox{\textwidth}{!}{\usebox{\ttlbox}}\else\usebox{\ttlbox}\fi\par
    \vspace{0.5mm}%
    {\footnotesize\color{black!60}\insertframesubtitle\par}%
  \end{center}%
  \vspace{-4.5mm}%
}
\setbeamersize{text margin left=0.55cm,text margin right=0.8cm}
```

## Card Styles (tcolorbox)

```latex
\tcbset{cardbase/.style={enhanced,boxrule=0pt,arc=3mm,
  left=3.5mm,right=3.5mm,top=1.8mm,bottom=1.8mm,
  colback=softblue,colframe=softblue,
  drop fuzzy shadow=black!22,fontupper=\footnotesize,before upper=\raggedright}}
\newtcolorbox{card}[1][]{cardbase,#1}
\newtcolorbox{darkcard}[1][]{cardbase,colback=mnitblue,colframe=mnitblue,coltext=white,#1}
\newtcolorbox{greencard}[1][]{cardbase,colback=softgreen,colframe=softgreen,#1}
\newtcolorbox{redcard}[1][]{cardbase,colback=softred,colframe=softred,#1}

\newcommand{\cardtitle}[1]{{\bfseries\color{mnitblue}\normalsize #1\par}\vspace{1mm}}
\newcommand{\cardlabel}[1]{{\bfseries\color{labelgold}\scriptsize #1\par}\vspace{0.5mm}}

\newcommand{\numcircle}[1]{\tikz[baseline=(c.base)]\node[circle,fill=mnityellow,text=mnitblue,
  font=\bfseries\footnotesize,inner sep=0pt,minimum size=6.2mm](c){#1};}
```

## Diagram Styles (TikZ)

```latex
\tikzset{
  flowbox/.style={rounded corners=2.5mm,draw=none,fill=lavender,text=mnitblue!85!black,
    align=center,minimum height=8mm,text width=2.5cm,font=\small,inner sep=4pt},
  flowarrow/.style={-{Stealth[length=2mm]},thick,draw=mnitblue},
  smallbox/.style={rounded corners=2mm,draw=none,fill=lavender,text=mnitblue!85!black,
    align=center,minimum height=7mm,text width=2.15cm,font=\scriptsize,inner sep=3pt},
  pill/.style={rounded corners=3.2mm,draw=none,fill=lavender,text=mnitblue,
    align=center,font=\scriptsize\bfseries,inner sep=5pt,minimum height=6.5mm},
  stepcard/.style={rounded corners=3mm,draw=none,fill=softblue,
    drop shadow={shadow xshift=0.5mm,shadow yshift=-0.6mm,fill=black,opacity=0.2},
    align=left,text width=2.75cm,minimum height=2.75cm,inner sep=3mm,font=\small,anchor=north west}
}
```

## Compilation Debugging Checklist

1. Run `tectonic --keep-logs file.tex`
2. Check `.log` for `! ` errors (halt-on-error)
3. Fix errors in order:
   - Undefined control sequence → missing package or typo
   - Missing $ inserted → math mode needed
   - Misplaced alignment tab → `&` needs `\&`
   - Bad math environment delimiter → `$$` vs `$` mismatch
   - Extra `}` → stray brace in card/frame title
   - No line here to end → `\\` in wrong context
4. Recompile until clean (warnings OK)
5. Verify page count with `pdfinfo file.pdf`
6. Visual check: open PDF, confirm template fidelity (colors, fonts, bottom bar, logo position)