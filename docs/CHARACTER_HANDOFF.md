# キャラクター企画室との受け渡し案

PR #8 の200枚（196807d）と #9 の制作基準（4af85d5）を照合。C001〜C200とA001〜A200は全件対応。性能側の name、occupation、species は生成時の仮値。現行の姓20×名10は固有名部分が繰り返され、職業候補も40種。企画上の固有名重複回避・80職種目標を満たす根拠には使えない。世界観、美術コンセプト、命名方式、配分は企画候補。人物承認と画像承認を分ける。

## 分担と更新手順

1. 企画室が CHARACTER_DESIGN、CHARACTER_WORLD、CHARACTER_NAMING、CHARACTER_DISTRIBUTION、CHARACTER_AUDIT、CHARACTER_DECISION_LOG（各.md）、prompts/characters/、人物データを管理する。人物、関係、フレーバー、個別プロンプトの変更は企画側でレビュー。Codexはゲーム、性能、バランス、自動検証、レイアウト、UI、画像制作・実装と結合検査を担当。
2. 企画室は data/characters.json に一部の人物から配列で提出できる。未受領の人物ファイルは作らない。CSVは同じ承認版の照合用。承認済み行の改訂中は前版を維持し、改訂案を別ブランチで審議する。承認日時・対象・変更点を決定履歴に記録し、承認後にJSONとCSVを同時更新する。
3. Codexが python3 -m src.characters と python3 -m unittest discover -s tests を実行。承認根拠は人が履歴と照合する。エラー時は公開更新を止め旧版を維持。画像制作はV1.1に従い、画風承認前の量産なし。
4. 既存候補属性は別ファイル。表示上の種族変更や属性提案は得点・生産に反映しない。将来参照効果を試す場合はID別差分・分布と同一山順での得点影響を先に確認し、別の仕様変更として判断する。

## 提案する共通列

UTF-8。JSONの各行とCSVのヘッダーに次の文字列7項目を含める。CSVは任意で、存在時は順不同で7列を照合する。

```csv
card_id,art_id,status,approval_ref,name,occupation,species
```

- card_id と art_id は性能原本の組を維持。重複・範囲外・不一致はエラー。
- status は draft / pending / approved / rejected。approved は全列必須。approval_ref はユーザー承認を記録した決定項目への参照。プログラムは参照の実在・正当性まで判定しない。
- name はカード表示名。追加列の固有名、年齢感、性格、関係性などは企画室管理。追加列は現在表示・照合対象外。受領形式が異なる場合は入力変換を調整する。
- src.characters.display_rows() は承認済みの3表示項目だけを優先し、未受領・未承認行は仮設定を返す。性能変更や人物情報の逆書き込みは行わない。ゲームは pool200.json を直接参照する。人物設定から性能を推定しない。
