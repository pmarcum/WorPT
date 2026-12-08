<!--------------------------------------
   SCREEN SHOT
--------------------------------------->
<table>
<tr>
<td>
<font size="3"><b>isANONtravel</b></font>
<br>
<img src="https://lh3.googleusercontent.com/d/1BZUJ-Wzdl-T8crM779V0AoAxww-myF64" width=60%>
</td>
<td>
<details>
<summary><b>isANONtravel</b> (description)</summary>
<b>isANONtravel</b> is a table of project tasks, organized under task categories, as specified by the TASKS page in the
WorPT spreadsheet. The task lead and team members assisting with each task are specified as well. No
level-of-effort information is given in this table, only tasks and assignments to illustrate team member involvement. 
</details>
</td>
</tr>
</table>
<hr>

<!--------------------------------------
   HOW TO USE
--------------------------------------->
<b>HOW TO USE:</b>

<!-- - - - - - - - - - - - - - - - - - - - - - - - - - - - 
             Special Packages
- - - - - - - - - - - - - - - - - - - - - - - - - - - - -->
<details>
<summary><b>Load worpt.sty</b> [<i>one-time-only task</i> for inclusion of any/all WorPT files]</summary>
Add this line to the preamble of your document, as the last package loaded (after aastex, xcolor, hyperref and the rest). It loads only the few packages the WorPT tables need, and skips any your document has already loaded. The file <code>worpt.sty</code> comes with the tables (see https://github.com/pmarcum/WorPT/blob/main/latexTableTemplates/WorPTpackages for more info).
<pre><code>
\usepackage{worpt}
</code></pre>
</details>

<!-- - - - - - - - - - - - - - - - - - - - - - - - - - - - 
             Putting File Contents Into Document
- - - - - - - - - - - - - - - - - - - - - - - - - - - - -->
<details>
<summary><mark><b>How To Put File Contents Into Your Document</b></mark> [<i>one-time-only task for inclusion of this file</i>]</summary> 
<ol>
<li>COPY the lines in the code block below, then</li>
<li>PASTE into your document WHERE you want the content to appear, then</li>
<li>MODIFY the editable lines you just pasted in your document as needed. The lines that may be edited (or even deleted altogether if not wanted) are indicated by highlight below. </li><br>
Refer to <b>Customizations</b> section below to add personal preferences in the gap between \input and \begin{isANONtravel} lines below.

</ol>
   
<pre><code>
%::::::::::::::::: start isANONtravel ::::::::::::::::::::
\input{isANONtravel}  % reset file parameters

\begin{isANONtravel}
\caption{\protect\normalsize \newline \newline
\textbf{Notes and assumptions}:
\newline \newline
While final destinations are not known at this time, domestic and international costs are estimated based on values taken from NASA Travel Guidebook using historical averages for a \daysPerDomesticTrip-- and \daysPerInternationalTrip--day conference for U.S. and European cities, resp., likely to host topical meetings aligned with the science of the proposed work. Domestic lodging and per diem rates are set by the GSA; international lodging and per diem are set by the Dept. of State (note that M\&IE is included in the per diem values shown here).
% \newline \newline \noindent {\color{red}[Say what each year's travel funds are for.]}
\newline \newline \underline{\scshape{domestic}}:
per diem$+$M\&IE, car rental/day at \$\domesticPerDiemDollars\ and \$\domesticGroundTravelDollars, resp.
\newline \newline \underline{\scshape{international}}:
per diem$+$M\&IE, public transport/day estimated at  \$\internationalPerDiemDollars\ and \$\internationalGroundTravelDollars, resp.
\newline \newline All travel will be to present science results of this project at conferences and/or visits to home institutions of the team members for in-person collaboration. Note that above values above do not include institutional overhead.}
\label{tab:isANONtravel}
\end{isANONtravel}
%::::::::::::::::::: end isANONtravel ::::::::::::::::::::::
</code></pre>


</details>

<!-- - - - - - - - - - - - - - - - - - - - - - - - - - - - 
             Customizations
- - - - - - - - - - - - - - - - - - - - - - - - - - - - -->
<details>
<summary><b>Customize appearance</b> [<i>do as many times as needed</i>]</summary>
The default table appearance is already optimized, minimizing the need to change table properties such as column widths. However, if you do find the need to make such changes, as well as changes to other properties such as column alignment, colors, font styles, you will need to copy/paste and then edit some additional formatting lines into your document. Specifically:
<ol>
<li>COPY any or all lines in the code block below that are related to the formatting parameter that you want to edit. The lines below show default values. You will edit those values to make desired changes.</li>
<li>PASTE the copied lines into your document into the gap <b>between</b> the \input and \begin{isANONtravel} lines. </li>
<li>EDIT the pasted lines in your document, as desired.</li>
NOTE: THe lines are grouped into categories to help you locate what you need. You can PICK AND CHOOSE the lines you want to paste into your document; you do not have to copy/paste all of the lines below (unless noted) and do not have to copy all lines within a group.<br>
<i>Highlights indicate what parts of the commands can be edited without breaking your LaTeX code.</i><br>
You can just comment out your added lines and recompile the document, if you want to return to default values.
</ol>

<!-- . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
                              Options   
<!-- . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . -->
<table>
 
<tr>
<td><b>Table orientation</b></td>
<td><pre><code>
\LandScapetrue          % will put the table in landscape mode
</code></pre>
Without this line, the table is set in landscape mode only when it needs to be: when it is wider than the page's text even with the least spacing between columns (below). In landscape mode the table is turned sideways, on a page of its own, a float like the other tables; in a two-column document in the aastex631 or revtex4-2 class (whose two columns rotating can't set a sideways table across), it is set where it is written instead, across both columns: the columns above it are balanced, and resume after it.
</td>
</tr>

<tr>
<td><b>A table too tall for one page</b></td>
<td><pre><code>
\def\TravelAcrossPages{<mark>auto</mark>}   % auto, always or never
\def\ContinuedFormat{<mark>\scriptsize\itshape</mark>}
\def\ContinuedBelowText{<mark>continued on next page</mark>}
\def\ContinuedAboveText{<mark>\tablename~\thetable\ (continued)</mark>}
</code></pre>
<i>auto</i> (the default): the table is one float when it fits on a page. When it doesn't (a long caption, for a large team), it is set where its paste-in block is and runs on over as many pages as it needs, upright or sideways (with <code>\LandScapetrue</code>, or when it needs landscape mode): the column headings are repeated at the top of each page, "continued" notes mark the breaks, and the caption comes once, at the end. <i>always</i> sets it that way even when it would fit; <i>never</i> always keeps it to one page.
</td>
</tr>

<tr>
<td><b>Trips per team member</b></td>
<td><pre><code>
\def\TripsBannerText{<mark>Trips per Team Member (summed over the \grantYears-year grant)</mark>}
\def\TripsRoleFormat#1{<mark>\textbf{#1}</mark>}
\def\TripsLabelFormat#1{<mark>\YearTripsDestLabelFontstyle{\color{\YearTripsDestLabelFontColor}{#1}}</mark>}
\def\TripsSideLineColor{<mark>gray!50</mark>}
</code></pre>
Under the costs, each team member with trips: their role (co-I 1, coll 2, with any tag) and their domestic and international trips over the grant. The list is split into two lists side by side (three when 17 or more people have trips), each running down before the next starts. In a table across pages, these rows can break across pages too.
</td>
</tr>

<tr>
<td><b>Table compactness</b></td>
<td><pre><code>
\def\SpaceBetweenRows{<mark>1.0</mark>}       % vertical compactness of rows
\def\SpaceBetweenColumns{<mark>5pt</mark>}    % bigger = wider spacing between columns (the most it gets)
\def\MinSpaceBetweenColumns{<mark>1pt</mark>} % the least spacing between columns before switching to landscape mode
</code></pre>
If the table is wider than the page's text, the spacing between its columns is made smaller, just enough for it to fit, but not below <code>\MinSpaceBetweenColumns</code>; if it still does not fit, the table is set in landscape mode.
<details>
<summary>reference image</summary>
<img src="https://lh3.googleusercontent.com/d/11nB6CliLC7Xj4pYc3E88ZEPDjcskKUj0" width=45%>
</details>
</td>
</tr>

<tr>
<td><b>Top banner color and font style</b></td>
<td><pre><code>
\def\BannerFontstyle#1{<mark>\textbf</mark>{#1}} % Bold-face for top banner "Travel Cost Details
\def\BannerColor{<mark>Blue</mark>}              % Color of the top "Travel Cost Details" banner
\def\BannerFontColor{<mark>White</mark>}         % Font color for top "Travel Cost Details" banner
</code></pre>
<details>
<summary>reference image</summary>
<img src="https://lh3.googleusercontent.com/d/1CB_e_g9cgl-p6bZrXiV2vaYLcRfnBo7A" width=45%>
</details>
</td>
</tr>

<tr>
<td><b>Column color shading</b></td>
<td><pre><code>
\def\PerTripShadingColor{<mark>gray!15</mark>}        % Shading color of "per trip" columns
</code></pre>
<details>
<summary>reference image</summary>
<img src="https://lh3.googleusercontent.com/d/1KABYTWPNODR3-QaHLInz-je8XuhoxTsV" width=45%>
</details>
</td>
</tr>

<tr>
<td><b>Column heading color and font style</b></td>
<td><pre><code>
\def\YearTripsDestLabelFontColor{<mark>Blue</mark>}   % Font color for "Year", "#TRips" and "Dest." column labels
\def\TotalLabelFontColor{<mark>Blue</mark>}           % Font color "Total" column label
\def\TotalLabelFontstyle#1{<mark>\textbf</mark>{#1}}       % Bold-face column label "Total"
\def\PerTripLabelFontColor{<mark>Blue</mark>}         % Font color of column labels for "per trip" section
\def\PerTripLabelFontstyle#1{<mark>\textbf</mark>{#1}}     % Bold-face column labels for "per trip" section
\def\YearTripsDestFontstyle#1{<mark>\textbf</mark>{#1}}% Bold-face "Year", "#Trips", "Dest." labels
\def\YearFontstyle#1{<mark>\textbf</mark>{#1}}        % Bold-face "Yr1", "YR2", etc labels
</code></pre>
<details>
<summary>reference image</summary>
<img src="https://lh3.googleusercontent.com/d/15WoAr8LTBeCeR_K4WR-drOVYS3wUpTTu" width=60%>
</details>
</td>
</tr>

<tr>
<td><b>Table columns - full control</b></td>
<td>
For more control over the table's layout (removing or adding vertical lines, changing column alignment, etc.), copy the
ENTIRE code below into your document after the table's <code>\input</code> line, and change it there.<br>
<u>IMPORTANT</u> keep the number of columns (any column type that is removed must be replaced by another). You may keep the settings (like <code>\PerTripShadingColor</code>) and set them as shown above, or write values in their place.
<pre><code>
\def\isANONtravelColumns{
 <mark>|lcl >{\columncolor{\PerTripShadingColor}[\tabcolsep][\PerTripShadingMargin]}</mark>
 <mark>l>{\columncolor{\PerTripShadingColor}[\tabcolsep][\PerTripShadingMargin]}</mark>
 <mark>l>{\columncolor{\PerTripShadingColor}[\tabcolsep][\PerTripShadingMargin]}</mark>
 <mark>l>{\columncolor{\PerTripShadingColor}[\tabcolsep][\PerTripShadingMargin]}</mark>
 <mark>l>{\columncolor{\PerTripShadingColor}[\tabcolsep][\PerTripShadingMargin]}</mark>
 <mark>ll|</mark>
}
</code></pre></td>
</tr>
</table>
</details>

<!--------------------------------------
   EXAMPLES 
--------------------------------------->
<details>
<summary><b>Examples</b></summary>
The below is an example of how one can change the appearance of the contents within a LaTeX document. Yellow highlights note the preferences that were changed, and yellow highlight in the rendered file/table indicate the changes related to preferences. 
   
<img src="https://lh3.googleusercontent.com/d/18diBKH53W4wdh0e5tBUuGUWZ9zEBmgvM" width=100%>

NOTE: To return to default values, all I have to do is comment-out (put a "%" at the line's beginning) the "\def" formatting lines that I pasted. 
</details>

<!--------------------------------------
   NUCLEAR OPTION 
--------------------------------------->
<details>
<summary><b>NUCLEAR OPTION</b> <i>[when nothing else works]</i></summary>
If you just cannot get the table to look like you want it to look, you can always copy/paste the entire isANONtravel.tex file that appears in the WorPT subfolder, into your document, and then edit at-will.  Some of the WorPT files involve complicated LaTeX code, so be sure that you have a good mastery of LaTeX and know what you are doing before implementing this option!
</details>
