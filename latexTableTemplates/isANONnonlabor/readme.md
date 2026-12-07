<!--------------------------------------
   SCREEN SHOT
--------------------------------------->
<table>
<tr>
<td>
<font size="3"><b>isANONnonlabor</b></font>
<br>
<img src="https://lh3.googleusercontent.com/d/1qunfPtaL4IOkVOadEu2DLIWkCDcZjGSG" width=70%>
</td>
<td>
<details>
<summary><b>isANONnonlabor</b> (description)</summary>
<b>isANONnonlabor</b> is a table of budget items that include everything except work-effort.  Items such as publication costs, equipment, computers, etc. are included in this table.  Also, rolled-up lines for domestic and international travel are included in the table automatically through the script. (A detailed break-out of travel expenses is provided in the isANONtravel.tex file).<br>
<i>Red font in WorPT file captions flag words that need to be replaced with valid proposal information.</i>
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
Refer to <b>Customizations</b> section below to add personal preferences in the gap between \input and \begin{isANONnonlabor} lines below.

</ol>
    
<pre><code>
%:::::::::::::::::: start isANONnonlabor ::::::::::::::::::::
\input{isANONnonlabor}   % reset parameters

\begin{isANONnonlabor}
\caption{
\protect\normalsize \newline \newline
\textbf{Notes and assumptions}:
\newline \newline
{\color{red}\underline{\scshape{Equipment Costs}}: [Describe the equipment requested, by year, and why it is needed.]}
\newline \newline
\underline{\scshape{Travel}}: refer to Table\,\ref{tab:isANONtravel}. \newline \newline
{\color{red}\underline{\scshape{Publication Costs}}: [Say how many papers are planned and how their publication costs were estimated.]}
\newline \newline
{\color{red}\underline{\scshape{Materials and Supplies}}: [Describe the materials and supplies requested, and why they are needed.]}}
\label{tab:isANONnonlabor}
\end{isANONnonlabor}
%:::::::::::::::::: end isANONnonlabor ::::::::::::::::::::::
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
<li>PASTE the copied lines into your document into the gap <b>between</b> the \input and \begin{isANONnonlabor} lines. </li>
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
<td><b>A table too tall for one page</b></td>
<td><pre><code>
\def\NonlaborAcrossPages{<mark>auto</mark>}   % auto, always or never
\def\ContinuedFormat{<mark>\scriptsize\itshape</mark>}
\def\ContinuedBelowText{<mark>continued on next page</mark>}
\def\ContinuedAboveText{<mark>\tablename~\thetable\ (continued)</mark>}
</code></pre>
<i>auto</i> (the default): the table is one float when it fits on a page. When it doesn't (a long budget), it is set where its paste-in block is and runs on over as many pages as it needs: the column headings are repeated at the top of each page, "continued" notes mark the breaks, and the caption comes once, at the end. <i>always</i> sets it that way even when it would fit; <i>never</i> always keeps it to one page.
</td>
</tr>

<tr>
<td><b>Table compactness</b></td>
<td><pre><code>
\def\SpaceBetweenRows{<mark>1.0</mark>}               % vertical compactness of rows
\def\SpaceBetweenColumns{<mark>5pt</mark>}            % spacing between columns
</code></pre>
<details>
<summary>reference image</summary>
<img src="https://lh3.googleusercontent.com/d/1zKXhNimopI3-QFl46DlKd1jBUC4CrNoe" width=50%>
</details>
</td>
</tr>

<tr>
<td><b>Color and font style of top-row banner</b></td>
<td>
For fontstyle changes, the "\textbf" can be changed to "\emph" for italics, or can<br>
be turned into plain test by removing the "\textbf", eg {{#1}}
<pre><code>
\def\BannerColor{<mark>Blue</mark>}            % "Equipment, Travel, Supplies, Page Charges" banner color
\def\BannerFontColor{<mark>White</mark>}       % "Equipment, Travel, Supplies, Page Charges" banner font color
\def\BannerFontstyle#1{<mark>\textbf</mark>{#1}}% boldface "Equipment, Travel, Supplies, Page Charges" banner
</code></pre>
<details>
<summary>reference image</summary>
<img src="https://lh3.googleusercontent.com/d/1rmODTjd-c463aTuAQafbt1jyEICW8dg_" width=50%>
</details>
</td>
</tr>

<tr>
<td><b>Column label colors and font styles</b></td>
<td>
For fontstyle changes, the "\textbf" can be changed to "\emph" for italics, or can<br>
be turned into plain test by removing the "\textbf", eg {{#1}}
<pre><code>
\def\CostLabelColor{<mark>Blue</mark>}         % "Cost Category" column label color
\def\ColumnFontstyle#1{<mark>\textbf</mark>{#1}}% boldface "Cost Category", "Y1, Y2, ..." column labels 
\def\YearLabelColor{<mark>Blue</mark>}         % "Y1", "Y2", etc  column label color
\def\TotalLabelColor{<mark>Blue</mark>}        % "Total" column label color
\def\TotalFontstyle#1{<mark>\textbf</mark>{#1}}% boldface "Total ..." column label
</code></pre>
<details>
<summary>reference image</summary>
<img src="https://lh3.googleusercontent.com/d/1UC6l_4_C85egHLEFWuhMRWfQaI_6P7So" width=50%>
</details>
</td>
</tr>

<tr>
<td><b>Font styles for Major budget item rows</b></td>
<td>
For fontstyle changes, the "\textbf" can be changed to "\emph" for italics, or can<br>
be turned into plain test by removing the "\textbf", eg {{#1}}
<pre><code>
\def\MajorCatFontstyle#1{<mark>\textbf</mark>{#1}}   % boldface budget (excl. domestic, internat'l Travel rows) 
\def\MajorAmountFontstyle#1{<mark>\textbf</mark>{#1}}% boldface budget (excl. Total, domestic, internat'l Travel rows) 
\def\MajorCatTotalFontstyle#1{<mark>\textbf</mark>{#1}} % boldface Total budget (excl. domestic, internat'l Travel rows) 
</code></pre>
<details>
<summary>reference image</summary>
<img src="https://lh3.googleusercontent.com/d/1EkA1jToqM91FZdJkIMAaHtNO4lWIS1ct" width=50%>
</details>
</td>
</tr>

<tr>
<td><b>Font styles for travel sub-category item rows</b></td>
<td>
For fontstyle changes, the "\textbf" can be changed to "\emph" for italics, or can<br>
be turned into plain test by removing the "\textbf", eg {{#1}}
<pre><code>
\def\TravelSubcatFontstyle#1{<mark>\textit</mark>{#1}}       % italicize "domestic", "internat'l" rows 
\def\TravelSubcatAmountFontstyle#1{<mark>\textit</mark>{#1}} % italicize "domestic", "internat'l" Travel values 
\def\TravelSubcatTotalFontstyle#1{<mark>\textit</mark>{#1}}  % italicize Total,"Domestic"/"International" Travel sums 
</code></pre>
<details>
<summary>reference image</summary>
<img src="https://lh3.googleusercontent.com/d/1MdBbFNMZj7bFb58of5cYhJT1o4OOA-_u" width=60%>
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
\def\isANONnonlaborColumns{
  <mark>|l|*{\LastYearPlusOne}{l|}</mark>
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
   
<img src="https://lh3.googleusercontent.com/d/192tiTOaQY48SEWD-KwONR_Ly6NoiDFFY" width=70%>

NOTE: To return to default values, all I have to do is comment-out (put a "%" at the line's beginning) the "\def" formatting lines that I pasted. 
</details>

<!--------------------------------------
   NUCLEAR OPTION 
--------------------------------------->
<details>
<summary><b>NUCLEAR OPTION</b> <i>[when nothing else works]</i></summary>
If you just cannot get the table to look like you want it to look, you can always copy/paste the entire isANONnonlabor.tex file that appears in the WorPT subfolder, into your document, and then edit at-will.  Some of the WorPT files involve complicated LaTeX code, so be sure that you have a good mastery of LaTeX and know what you are doing before implementing this option!
</details>
