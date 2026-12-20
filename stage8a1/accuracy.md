# Accuracy and correction agreement

Strict Copy Editing, one hit per annotated location under the unchanged [Stage 8A matching policy](../stage8a/score.py). All profiles use the same inputs. A different first proposal means its entire edited passage differs from the reference at that location. This includes equivalent alternatives. No edit means a matched explanation. Unmatched proposals are outside those three columns. All word counts use whitespace.

|Sample|Words|TP|FP|FN|Precision|Recall|F1|FP/1k|Exact first|Different first|No edit|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|A before|9253|185|100|16|64.9%|92.0%|76.1%|10.81|139|45|1|
|A after|9253|185|100|16|64.9%|92.0%|76.1%|10.81|139|45|1|
|B before|9863|189|91|92|67.5%|67.3%|67.4%|9.23|189|0|0|
|B after|9863|247|90|34|73.3%|87.9%|79.9%|9.13|247|0|0|
|C before|9015|234|125|107|65.2%|68.6%|66.9%|13.87|234|0|0|
|C after|9015|285|125|56|69.5%|83.6%|75.9%|13.87|285|0|0|
|D before|4318|150|4|91|97.4%|62.2%|75.9%|0.93|148|2|0|
|D after|4318|219|4|22|98.2%|90.9%|94.4%|0.93|217|1|1|
|E before|11328|72|130|165|35.6%|30.4%|32.8%|11.48|56|16|0|
|E first|11328|118|130|119|47.6%|49.8%|48.7%|11.48|102|16|0|
|E after|11328|118|120|119|49.6%|49.8%|49.7%|10.59|102|16|0|
|F before|998|22|0|36|100.0%|37.9%|55.0%|0.00|20|2|0|
|F after|998|40|0|18|100.0%|69.0%|81.6%|0.00|38|2|0|

A–D are development replays. E first is the first run on v1. E after includes safety changes informed by that run. F is a completely separate confirmation sample scored once per engine after those changes. No switches or labels changed between engines.

## Passage counts and sources

|Set|Passages|Without labels|With multiple labels|Positive locations|Presumed historical|
|---|---:|---:|---:|---:|---:|
|A · holdout|520|321|2|201|480|
|B · reserve|500|219|0|281|500|
|C · final|500|160|1|341|450|
|D · independent|500|261|2|241|0|
|E · unseen|500|264|1|237|350|
|F · confirmation|120|63|1|58|0|

The [Stage 8A source notes](../stage8a/README.md) describe A–D. [Provenance and sampling](verification.md) describes E and F. [Annotation review](editorial-audit.md) identifies seven unclosed quotations retained as misses in E and F.

## Novelty check

The first v1 run includes all 500 passages. The additional table excludes matches to either the input or reference after case and whitespace normalization against the earlier Stage 8A sets, Stage 7A archive and text fields in the legacy corpus cases. Repeated source indices are 275, 280, 284, 285, 287, 288, 290, 295, 296, 297, 299, 301, 310, 313, 315, 317, 321, 322, 326, 328, 333, 335, 344, 347, 349, 350, 351, 352, 353, 354, 357, 359, 360, 365, 368, 372, 376, 377, 378, 380, 383. No passages were removed from the primary scores. Source overlap and adaptation of historical prose limit independence.

|Sample|Words|TP|FP|FN|Precision|Recall|F1|FP/1k|Exact first|Different first|No edit|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|distinct 459 before|10131|68|114|153|37.4%|30.8%|33.7%|11.25|52|16|0|
|distinct 459 first|10131|114|114|107|50.0%|51.6%|50.8%|11.25|98|16|0|
|distinct 459 after|10131|114|105|107|52.1%|51.6%|51.8%|10.36|98|16|0|
|original 150 before|1288|36|4|56|90.0%|39.1%|54.5%|3.11|35|1|0|
|original 150 first|1288|69|4|23|94.5%|75.0%|83.6%|3.11|68|1|0|
|original 150 after|1288|69|2|23|97.2%|75.0%|84.7%|1.55|68|1|0|
|published 350 before|10040|36|126|109|22.2%|24.8%|23.5%|12.55|21|15|0|
|published 350 first|10040|49|126|96|28.0%|33.8%|30.6%|12.55|34|15|0|
|published 350 after|10040|49|118|96|29.3%|33.8%|31.4%|11.75|34|15|0|

There were no normalized input or reference matches between the 120 confirmation passages and the earlier sets.

## Profile and subgroup results

Each linked file includes raw alert counts, per-rule metrics, exact hit keys, changes and review items. “Spoken” uses double-quote spans, including quoted emphasis. Historical describes the underlying text, including synthetic changes. Contemporary means original agent-written scenes. Style preferences, advisory dialogue and duplicate proposals follow Stage 8A exclusions. Treat the sets separately because they differ in genre, length, mutation rates and label coverage.

### [A](replay/accuracy.json)

|Sample|Words|TP|FP|FN|Precision|Recall|F1|FP/1k|Exact first|Different first|No edit|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|General Fiction before|9253|132|100|69|56.9%|65.7%|61.0%|10.81|87|45|0|
|Strict Copy Editing before|9253|185|100|16|64.9%|92.0%|76.1%|10.81|139|45|1|
|Custom Author Profile before|9253|132|100|69|56.9%|65.7%|61.0%|10.81|87|45|0|
|Strict spelling before|9253|60|98|0|38.0%|100.0%|55.0%|10.59|16|44|0|
|Strict grammar before|9253|8|0|3|100.0%|72.7%|84.2%|0.00|8|0|0|
|Strict grammar.agreement before|9253|2|0|1|100.0%|66.7%|80.0%|0.00|2|0|0|
|Strict commas before|9253|4|2|0|66.7%|100.0%|80.0%|0.22|4|0|0|
|Strict punctuation before|9253|57|0|11|100.0%|83.8%|91.2%|0.00|57|0|0|
|Strict dialogue before|9253|3|0|0|100.0%|100.0%|100.0%|0.00|2|1|0|
|Strict style before|9253|53|0|2|100.0%|96.4%|98.1%|0.00|52|0|1|
|Strict narration before|9203|182|100|15|64.5%|92.4%|76.0%|10.87|137|44|1|
|Strict spoken before|50|3|0|1|100.0%|75.0%|85.7%|0.00|2|1|0|
|Strict historical before|8951|168|99|12|62.9%|93.3%|75.2%|11.06|123|44|1|
|Strict contemporary before|302|17|1|4|94.4%|81.0%|87.2%|3.31|16|1|0|
|General Fiction after|9253|132|100|69|56.9%|65.7%|61.0%|10.81|87|45|0|
|Strict Copy Editing after|9253|185|100|16|64.9%|92.0%|76.1%|10.81|139|45|1|
|Custom Author Profile after|9253|132|100|69|56.9%|65.7%|61.0%|10.81|87|45|0|
|Strict spelling after|9253|60|98|0|38.0%|100.0%|55.0%|10.59|16|44|0|
|Strict grammar after|9253|8|0|3|100.0%|72.7%|84.2%|0.00|8|0|0|
|Strict grammar.agreement after|9253|2|0|1|100.0%|66.7%|80.0%|0.00|2|0|0|
|Strict commas after|9253|4|2|0|66.7%|100.0%|80.0%|0.22|4|0|0|
|Strict punctuation after|9253|57|0|11|100.0%|83.8%|91.2%|0.00|57|0|0|
|Strict dialogue after|9253|3|0|0|100.0%|100.0%|100.0%|0.00|2|1|0|
|Strict style after|9253|53|0|2|100.0%|96.4%|98.1%|0.00|52|0|1|
|Strict narration after|9203|182|100|15|64.5%|92.4%|76.0%|10.87|137|44|1|
|Strict spoken after|50|3|0|1|100.0%|75.0%|85.7%|0.00|2|1|0|
|Strict historical after|8951|168|99|12|62.9%|93.3%|75.2%|11.06|123|44|1|
|Strict contemporary after|302|17|1|4|94.4%|81.0%|87.2%|3.31|16|1|0|

Strict recovered 0 locations and lost 0. New unmatched locations 1, removed 1.

### [B](replay/reserve-scores.json)

|Sample|Words|TP|FP|FN|Precision|Recall|F1|FP/1k|Exact first|Different first|No edit|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|General Fiction before|9863|159|91|122|63.6%|56.6%|59.9%|9.23|159|0|0|
|Strict Copy Editing before|9863|189|91|92|67.5%|67.3%|67.4%|9.23|189|0|0|
|Custom Author Profile before|9863|159|91|122|63.6%|56.6%|59.9%|9.23|159|0|0|
|Strict spelling before|9863|30|81|0|27.0%|100.0%|42.6%|8.21|30|0|0|
|Strict grammar before|9863|80|0|90|100.0%|47.1%|64.0%|0.00|80|0|0|
|Strict grammar.agreement before|9863|61|0|59|100.0%|50.8%|67.4%|0.00|61|0|0|
|Strict commas before|9863|0|10|0|0.0%|—|0.0%|1.01|0|0|0|
|Strict punctuation before|9863|25|0|0|100.0%|100.0%|100.0%|0.00|25|0|0|
|Strict dialogue before|9863|24|0|2|100.0%|92.3%|96.0%|0.00|24|0|0|
|Strict style before|9863|30|0|0|100.0%|100.0%|100.0%|0.00|30|0|0|
|Strict narration before|8572|165|77|90|68.2%|64.7%|66.4%|8.98|165|0|0|
|Strict spoken before|1291|24|14|2|63.2%|92.3%|75.0%|10.84|24|0|0|
|Strict historical before|9863|189|91|92|67.5%|67.3%|67.4%|9.23|189|0|0|
|General Fiction after|9863|217|90|64|70.7%|77.2%|73.8%|9.13|217|0|0|
|Strict Copy Editing after|9863|247|90|34|73.3%|87.9%|79.9%|9.13|247|0|0|
|Custom Author Profile after|9863|217|90|64|70.7%|77.2%|73.8%|9.13|217|0|0|
|Strict spelling after|9863|30|81|0|27.0%|100.0%|42.6%|8.21|30|0|0|
|Strict grammar after|9863|138|0|32|100.0%|81.2%|89.6%|0.00|138|0|0|
|Strict grammar.agreement after|9863|112|0|8|100.0%|93.3%|96.6%|0.00|112|0|0|
|Strict commas after|9863|0|9|0|0.0%|—|0.0%|0.91|0|0|0|
|Strict punctuation after|9863|25|0|0|100.0%|100.0%|100.0%|0.00|25|0|0|
|Strict dialogue after|9863|24|0|2|100.0%|92.3%|96.0%|0.00|24|0|0|
|Strict style after|9863|30|0|0|100.0%|100.0%|100.0%|0.00|30|0|0|
|Strict narration after|8572|223|76|32|74.6%|87.5%|80.5%|8.87|223|0|0|
|Strict spoken after|1291|24|14|2|63.2%|92.3%|75.0%|10.84|24|0|0|
|Strict historical after|9863|247|90|34|73.3%|87.9%|79.9%|9.13|247|0|0|

Strict recovered 58 locations and lost 0. New unmatched locations 1, removed 2.

### [C](replay/final-scores.json)

|Sample|Words|TP|FP|FN|Precision|Recall|F1|FP/1k|Exact first|Different first|No edit|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|General Fiction before|9015|203|125|138|61.9%|59.5%|60.7%|13.87|203|0|0|
|Strict Copy Editing before|9015|234|125|107|65.2%|68.6%|66.9%|13.87|234|0|0|
|Custom Author Profile before|9015|203|125|138|61.9%|59.5%|60.7%|13.87|203|0|0|
|Strict spelling before|9015|31|106|0|22.6%|100.0%|36.9%|11.76|31|0|0|
|Strict grammar before|9015|76|0|85|100.0%|47.2%|64.1%|0.00|76|0|0|
|Strict grammar.agreement before|9015|42|0|60|100.0%|41.2%|58.3%|0.00|42|0|0|
|Strict commas before|9015|39|19|18|67.2%|68.4%|67.8%|2.11|39|0|0|
|Strict punctuation before|9015|28|0|0|100.0%|100.0%|100.0%|0.00|28|0|0|
|Strict dialogue before|9015|29|0|4|100.0%|87.9%|93.5%|0.00|29|0|0|
|Strict style before|9015|31|0|0|100.0%|100.0%|100.0%|0.00|31|0|0|
|Strict narration before|7976|203|92|104|68.8%|66.1%|67.4%|11.53|203|0|0|
|Strict spoken before|1039|31|33|3|48.4%|91.2%|63.3%|31.76|31|0|0|
|Strict historical before|8598|209|124|106|62.8%|66.3%|64.5%|14.42|209|0|0|
|Strict contemporary before|417|25|1|1|96.2%|96.2%|96.2%|2.40|25|0|0|
|General Fiction after|9015|254|125|87|67.0%|74.5%|70.6%|13.87|254|0|0|
|Strict Copy Editing after|9015|285|125|56|69.5%|83.6%|75.9%|13.87|285|0|0|
|Custom Author Profile after|9015|254|125|87|67.0%|74.5%|70.6%|13.87|254|0|0|
|Strict spelling after|9015|31|106|0|22.6%|100.0%|36.9%|11.76|31|0|0|
|Strict grammar after|9015|127|0|34|100.0%|78.9%|88.2%|0.00|127|0|0|
|Strict grammar.agreement after|9015|90|0|12|100.0%|88.2%|93.8%|0.00|90|0|0|
|Strict commas after|9015|39|19|18|67.2%|68.4%|67.8%|2.11|39|0|0|
|Strict punctuation after|9015|28|0|0|100.0%|100.0%|100.0%|0.00|28|0|0|
|Strict dialogue after|9015|29|0|4|100.0%|87.9%|93.5%|0.00|29|0|0|
|Strict style after|9015|31|0|0|100.0%|100.0%|100.0%|0.00|31|0|0|
|Strict narration after|7976|254|92|53|73.4%|82.7%|77.8%|11.53|254|0|0|
|Strict spoken after|1039|31|33|3|48.4%|91.2%|63.3%|31.76|31|0|0|
|Strict historical after|8598|260|124|55|67.7%|82.5%|74.4%|14.42|260|0|0|
|Strict contemporary after|417|25|1|1|96.2%|96.2%|96.2%|2.40|25|0|0|

Strict recovered 51 locations and lost 0. New unmatched locations 0, removed 0.

### [D](replay/independent-scores.json)

|Sample|Words|TP|FP|FN|Precision|Recall|F1|FP/1k|Exact first|Different first|No edit|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|General Fiction before|4318|144|4|97|97.3%|59.8%|74.0%|0.93|142|2|0|
|Strict Copy Editing before|4318|150|4|91|97.4%|62.2%|75.9%|0.93|148|2|0|
|Custom Author Profile before|4318|144|4|97|97.3%|59.8%|74.0%|0.93|142|2|0|
|Strict spelling before|4318|12|4|0|75.0%|100.0%|85.7%|0.93|10|2|0|
|Strict grammar before|4318|50|0|65|100.0%|43.5%|60.6%|0.00|50|0|0|
|Strict grammar.agreement before|4318|10|0|44|100.0%|18.5%|31.2%|0.00|10|0|0|
|Strict commas before|4318|43|0|19|100.0%|69.4%|81.9%|0.00|43|0|0|
|Strict punctuation before|4318|15|0|5|100.0%|75.0%|85.7%|0.00|15|0|0|
|Strict dialogue before|4318|24|0|2|100.0%|92.3%|96.0%|0.00|24|0|0|
|Strict style before|4318|6|0|0|100.0%|100.0%|100.0%|0.00|6|0|0|
|Strict narration before|3953|123|4|82|96.9%|60.0%|74.1%|1.01|121|2|0|
|Strict spoken before|365|27|0|9|100.0%|75.0%|85.7%|0.00|27|0|0|
|Strict contemporary before|4318|150|4|91|97.4%|62.2%|75.9%|0.93|148|2|0|
|General Fiction after|4318|213|4|28|98.2%|88.4%|93.0%|0.93|211|1|1|
|Strict Copy Editing after|4318|219|4|22|98.2%|90.9%|94.4%|0.93|217|1|1|
|Custom Author Profile after|4318|213|4|28|98.2%|88.4%|93.0%|0.93|211|1|1|
|Strict spelling after|4318|12|4|0|75.0%|100.0%|85.7%|0.93|11|1|0|
|Strict grammar after|4318|106|0|9|100.0%|92.2%|95.9%|0.00|105|0|1|
|Strict grammar.agreement after|4318|48|0|6|100.0%|88.9%|94.1%|0.00|48|0|0|
|Strict commas after|4318|53|0|9|100.0%|85.5%|92.2%|0.00|53|0|0|
|Strict punctuation after|4318|18|0|2|100.0%|90.0%|94.7%|0.00|18|0|0|
|Strict dialogue after|4318|24|0|2|100.0%|92.3%|96.0%|0.00|24|0|0|
|Strict style after|4318|6|0|0|100.0%|100.0%|100.0%|0.00|6|0|0|
|Strict narration after|3953|190|4|15|97.9%|92.7%|95.2%|1.01|188|1|1|
|Strict spoken after|365|29|0|7|100.0%|80.6%|89.2%|0.00|29|0|0|
|Strict contemporary after|4318|219|4|22|98.2%|90.9%|94.4%|0.93|217|1|1|

Strict recovered 69 locations and lost 0. New unmatched locations 0, removed 0.

### [E](replay/unseen-scores.json)

|Sample|Words|TP|FP|FN|Precision|Recall|F1|FP/1k|Exact first|Different first|No edit|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|General Fiction before|11328|72|130|165|35.6%|30.4%|32.8%|11.48|56|16|0|
|Strict Copy Editing before|11328|72|130|165|35.6%|30.4%|32.8%|11.48|56|16|0|
|Custom Author Profile before|11328|72|130|165|35.6%|30.4%|32.8%|11.48|56|16|0|
|Strict spelling before|11328|19|118|0|13.9%|100.0%|24.4%|10.42|3|16|0|
|Strict grammar before|11328|25|3|120|89.3%|17.2%|28.9%|0.26|25|0|0|
|Strict grammar.agreement before|11328|16|0|63|100.0%|20.3%|33.7%|0.00|16|0|0|
|Strict commas before|11328|23|9|29|71.9%|44.2%|54.8%|0.79|23|0|0|
|Strict punctuation before|11328|3|0|16|100.0%|15.8%|27.3%|0.00|3|0|0|
|Strict dialogue before|11328|2|0|0|100.0%|100.0%|100.0%|0.00|2|0|0|
|Strict narration before|6169|58|80|103|42.0%|36.0%|38.8%|12.97|51|7|0|
|Strict spoken before|5159|14|50|62|21.9%|18.4%|20.0%|9.69|5|9|0|
|Strict historical before|10040|36|126|109|22.2%|24.8%|23.5%|12.55|21|15|0|
|Strict contemporary before|1288|36|4|56|90.0%|39.1%|54.5%|3.11|35|1|0|
|General Fiction first|11328|118|130|119|47.6%|49.8%|48.7%|11.48|102|16|0|
|Strict Copy Editing first|11328|118|130|119|47.6%|49.8%|48.7%|11.48|102|16|0|
|Custom Author Profile first|11328|118|130|119|47.6%|49.8%|48.7%|11.48|102|16|0|
|Strict spelling first|11328|19|118|0|13.9%|100.0%|24.4%|10.42|3|16|0|
|Strict grammar first|11328|67|3|78|95.7%|46.2%|62.3%|0.26|67|0|0|
|Strict grammar.agreement first|11328|43|0|36|100.0%|54.4%|70.5%|0.00|43|0|0|
|Strict commas first|11328|27|9|25|75.0%|51.9%|61.4%|0.79|27|0|0|
|Strict punctuation first|11328|3|0|16|100.0%|15.8%|27.3%|0.00|3|0|0|
|Strict dialogue first|11328|2|0|0|100.0%|100.0%|100.0%|0.00|2|0|0|
|Strict narration first|6169|104|80|57|56.5%|64.6%|60.3%|12.97|97|7|0|
|Strict spoken first|5159|14|50|62|21.9%|18.4%|20.0%|9.69|5|9|0|
|Strict historical first|10040|49|126|96|28.0%|33.8%|30.6%|12.55|34|15|0|
|Strict contemporary first|1288|69|4|23|94.5%|75.0%|83.6%|3.11|68|1|0|
|General Fiction after|11328|118|120|119|49.6%|49.8%|49.7%|10.59|102|16|0|
|Strict Copy Editing after|11328|118|120|119|49.6%|49.8%|49.7%|10.59|102|16|0|
|Custom Author Profile after|11328|118|120|119|49.6%|49.8%|49.7%|10.59|102|16|0|
|Strict spelling after|11328|19|117|0|14.0%|100.0%|24.5%|10.33|3|16|0|
|Strict grammar after|11328|67|0|78|100.0%|46.2%|63.2%|0.00|67|0|0|
|Strict grammar.agreement after|11328|43|0|36|100.0%|54.4%|70.5%|0.00|43|0|0|
|Strict commas after|11328|27|3|25|90.0%|51.9%|65.9%|0.26|27|0|0|
|Strict punctuation after|11328|3|0|16|100.0%|15.8%|27.3%|0.00|3|0|0|
|Strict dialogue after|11328|2|0|0|100.0%|100.0%|100.0%|0.00|2|0|0|
|Strict narration after|6169|104|74|57|58.4%|64.6%|61.4%|12.00|97|7|0|
|Strict spoken after|5159|14|46|62|23.3%|18.4%|20.6%|8.92|5|9|0|
|Strict historical after|10040|49|118|96|29.3%|33.8%|31.4%|11.75|34|15|0|
|Strict contemporary after|1288|69|2|23|97.2%|75.0%|84.7%|1.55|68|1|0|

Strict recovered 46 locations and lost 0. New unmatched locations 0, removed 10.

### [F](replay/confirmation-scores.json)

|Sample|Words|TP|FP|FN|Precision|Recall|F1|FP/1k|Exact first|Different first|No edit|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|General Fiction before|998|22|0|36|100.0%|37.9%|55.0%|0.00|20|2|0|
|Strict Copy Editing before|998|22|0|36|100.0%|37.9%|55.0%|0.00|20|2|0|
|Custom Author Profile before|998|22|0|36|100.0%|37.9%|55.0%|0.00|20|2|0|
|Strict spelling before|998|3|0|0|100.0%|100.0%|100.0%|0.00|1|2|0|
|Strict grammar before|998|9|0|28|100.0%|24.3%|39.1%|0.00|9|0|0|
|Strict grammar.agreement before|998|4|0|19|100.0%|17.4%|29.6%|0.00|4|0|0|
|Strict commas before|998|5|0|8|100.0%|38.5%|55.6%|0.00|5|0|0|
|Strict punctuation before|998|3|0|0|100.0%|100.0%|100.0%|0.00|3|0|0|
|Strict dialogue before|998|2|0|0|100.0%|100.0%|100.0%|0.00|2|0|0|
|Strict narration before|953|20|0|33|100.0%|37.7%|54.8%|0.00|18|2|0|
|Strict spoken before|45|2|0|3|100.0%|40.0%|57.1%|0.00|2|0|0|
|Strict contemporary before|998|22|0|36|100.0%|37.9%|55.0%|0.00|20|2|0|
|General Fiction after|998|40|0|18|100.0%|69.0%|81.6%|0.00|38|2|0|
|Strict Copy Editing after|998|40|0|18|100.0%|69.0%|81.6%|0.00|38|2|0|
|Custom Author Profile after|998|40|0|18|100.0%|69.0%|81.6%|0.00|38|2|0|
|Strict spelling after|998|3|0|0|100.0%|100.0%|100.0%|0.00|1|2|0|
|Strict grammar after|998|25|0|12|100.0%|67.6%|80.6%|0.00|25|0|0|
|Strict grammar.agreement after|998|15|0|8|100.0%|65.2%|78.9%|0.00|15|0|0|
|Strict commas after|998|7|0|6|100.0%|53.8%|70.0%|0.00|7|0|0|
|Strict punctuation after|998|3|0|0|100.0%|100.0%|100.0%|0.00|3|0|0|
|Strict dialogue after|998|2|0|0|100.0%|100.0%|100.0%|0.00|2|0|0|
|Strict narration after|953|38|0|15|100.0%|71.7%|83.5%|0.00|36|2|0|
|Strict spoken after|45|2|0|3|100.0%|40.0%|57.1%|0.00|2|0|0|
|Strict contemporary after|998|40|0|18|100.0%|69.0%|81.6%|0.00|38|2|0|

Strict recovered 18 locations and lost 0. New unmatched locations 0, removed 0.

The [A–E review ledger](replay/review.jsonl) and [confirmation ledger](replay/confirmation-review.jsonl) give both original and proposed text. The [first results](replay/first-unseen-scores.json) are stored separately. The [diagnostic](replay/diagnostic.json) uses the original 33 definite and eight probable labels with its separate Stage 8A scoring conventions.
