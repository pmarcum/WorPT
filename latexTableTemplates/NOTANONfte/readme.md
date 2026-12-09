<!--------------------------------------
   SCREEN SHOT
--------------------------------------->
<table>
<tr>
<td>
<font size="3"><b>NOTANONfte</b></font>
<br>
<img src="https://lh3.googleusercontent.com/d/163QyNKDRQjd-_BOMecd9XvQKzac7pI-U" width=70%>
</td>
<td>
<details>
<summary><b>NOTANONfte</b> (description)</summary>
<b>NOTANONfte</b> shows the involved work effort, split out by year and by team member, and including work effort
that is both covered by this proposal's budget as well as efforts unfunded by this proposal.   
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
<p><b>Tags.</b> A team member's tag in WorPT (up to 6 characters, e.g. a node: FM) is printed after their name: Jane Doe (FM). <code>\renewcommand\WorPTtag[1]{...}</code> after <code>\usepackage{worpt}</code> changes how tags look.</p>

<details>
<summary><mark><b>How To Put File Contents Into Your Document</b></mark> [<i>one-time-only task for inclusion of this file</i>]</summary> 
<ol>
<li>COPY the lines in the code block below, then</li>
<li>PASTE into your document WHERE you want the content to appear, then</li>
<li>MODIFY the editable lines you just pasted in your document as needed. The lines that may be edited (or even deleted altogether if not wanted) are indicated by highlight below. </li><br>
Refer to <b>Customizations</b> section below to add personal preferences in the gap between \input and \begin{NOTANONfte} lines below.
</ol>
    
<pre><code>
%::::::::::::::::::: start NOTANONfte ::::::::::::::::::::::
\input{NOTANONfte}   % reset/define parameters
%\WorkEffortUnits{months}     % [optional] this table in months (or FTE); for all of them, put it in the preamble instead

\begin{NOTANONfte}
\caption{Summary of annual work effort for each team member, for effort funded and not funded by this proposal.}
% Consider referencing the section or table giving the detailed responsibilities, tied to tasks and science goals.
\label{tab:NOTANONfte}
\end{NOTANONfte}
%::::::::::::::::::: end NOTANONfte :::::::::::::::::::::::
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
<li>PASTE the copied lines into your document into the gap <b>between</b> the \input and \begin{NOTANONfte} lines. </li>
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

<tr>
<td><b>A table too tall for one page</b></td>
<td><pre><code>
\def\FteAcrossPages{<mark>auto</mark>}   % auto, always or never
\def\ContinuedFormat{<mark>\scriptsize\itshape</mark>}
\def\ContinuedBelowText{<mark>continued on next page</mark>}
\def\ContinuedAboveText{<mark>\tablename~\thetable\ (continued)</mark>}
</code></pre>
<i>auto</i> (the default): the table is one float when it fits on a page. When it doesn't (a large team), it is set where its paste-in block is and runs on over as many pages as it needs: the column headings are repeated at the top of each page, "continued" notes mark the breaks, and the caption comes once, at the end. <i>always</i> sets it that way even when it would fit; <i>never</i> always keeps it to one page.
</td>
</tr>

<tr>
<td><b>Table compactness</b></td>
<td><pre><code>
\def\SpaceBetweenRows{<mark>1.0</mark>}       % vertical compactness of rows
\def\SpaceBetweenColumns{<mark>5pt</mark>}    % spacing between columns
</code></pre>
<details>
<summary>reference image</summary>
<img src="https://lh3.googleusercontent.com/d/1xqj7YvCVUQxBL-1Fv6M0c8vQMPviGgOV" width=30%>
</details>
</td>
</tr>

<tr>
<td><b>Column label color and font style</b></td>
<td>
For fontstyle changes, the "\textbf" can be changed to "\emph" for italics, or can<br>
be turned into plain test by removing the "\textbf", eg {{#1}}
<pre><code>
\def\NameLabelFontstyle#1{<mark>\textbf</mark>{#1}}      % boldface "Name" column label
\def\RoleLabelFontstyle#1{<mark>\textbf</mark>{#1}}      % boldface "Role" column label
\def\CommitmentLabelFontstyle#1{<mark>\textbf</mark>{#1}}% boldface "Commitment (FTE)" column label
\def\YearLabelFontstyle#1{<mark>\textbf</mark>{#1}}      % boldface "Y1", "Y2", ...  column labels
\def\TotalLabelFontstyle#1{<mark>\textbf</mark>{#1}}     % boldface "Total" column label
</code></pre>
<details>
<summary>reference image</summary>
<img src="https://lh3.googleusercontent.com/d/1BMSYTdkE-ChzBAV8T15hZA67JJlEmC9J" width=70%>
</details>
</td>
</tr>

<tr>
<td><b>Color, labeling, font style of category banners</b></td>
<td><pre><code>
\def\SectionBannerColor{<mark>Blue</mark>}              % color of banners separating the 3 sections 
\def\SectionBannerFontColor{<mark>White</mark>}         % font color of banners separating the 3 sections 
\def\SectionBannerFontstyle#1{<mark>\textbf</mark>{#1}}  % boldface text in banners separating the 3 sections
\def\FteFundedBannerText{<mark>Work Efforts Funded By This Proposal</mark>}
\def\FteUnfundedBannerText{<mark>Work Efforts Proposed but NOT Funded By This Proposal</mark>}
\def\FteBothBannerText{<mark>Total Work Efforts Proposed (Funded $+$ Unfunded)</mark>}
</code></pre>
<details>
<summary>reference image</summary>
<img src="https://lh3.googleusercontent.com/d/11rh1t_PvnKtnVk5UFvHyqPvfTAbnL-Sw" width=50%>
</details>
</td>
</tr>

<tr>
<td><b>Color, labeling, font style of category totals</b></td>
<td><pre><code>
\def\FteFundedSummaryText{<mark>Total Funded Work Effort</mark>}
\def\FteUnfundedSummaryText{<mark>Total Unfunded Work Effort</mark>}
\def\FteBothSummaryText{<mark>Total Funded $+$ Unfunded Work Effort</mark>}
\def\TotalWorkEffortFontstyle#1{<mark>\textbf</mark>{#1}}% boldface text in "Total .... Work Effort" line at section end
\def\TotalWorkEffortFontColor{<mark>Blue</mark>}        % font color of "Total ... Work Effort" line at section end
</code></pre>
<details>
<summary>reference image</summary>
<img src="https://lh3.googleusercontent.com/d/1_eISEUxZ67brf0oYlZ9iLEFzqngz3rAl" width=50%>
</details>
</td>
</tr>

<tr>
<td><b>Faint horizontal line and zeros</b></td>
<td><pre><code>
\def\FaintHorizontalLine{\arrayrulecolor{lightgray!40}\hline} % faint line above summary line
\def\FaintZeros#1{{\color{gray!40}{#1}}}  % faint zero values
</code></pre>
<details>
<summary>reference image</summary>
<img src="https://lh3.googleusercontent.com/d/1PUr-sHjri_zLa-k3Z6px7LafwBEuc86n" width=60%>
</details>
</td>
</tr>

<tr>
<td><b>Table columns - full control</b></td>
<td>
For more control over the table's layout (removing or adding vertical lines, changing column alignment, etc.), copy the
ENTIRE code below into your document after the table's <code>\input</code> line, and change it there.<br>
<u>IMPORTANT</u> keep the number of columns (any column type that is removed must be replaced by another) and <code>\LastYearPlusOne</code> (WorPT sets it from the number of years).
<pre><code>
\def\NOTANONfteColumns{
<mark>|l|l|*{\LastYearPlusOne}{c|}</mark>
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
   
   <img src="https://lh3.googleusercontent.com/d/1lgjhGVLZIE0gxGwt5Maeg9_FWxXJeF2F" width=60%>

NOTE: To return to default values, all I have to do is comment-out (put a "%" at the line's beginning) the "\def" formatting lines that I pasted. 
</details>

<!--------------------------------------
   NUCLEAR OPTION 
--------------------------------------->
<details>
<summary><b>NUCLEAR OPTION</b> <i>[when nothing else works]</i></summary>
If you just cannot get the table to look like you want it to look, you can always copy/paste the entire NOTANONfte.tex file that appears in the WorPT subfolder, into your document, and then edit at-will.  Some of the WorPT files involve complicated LaTeX code, so be sure that you have a good mastery of LaTeX and know what you are doing before implementing this option!
</details>
