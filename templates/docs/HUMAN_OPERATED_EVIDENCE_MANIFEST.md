# Human-operated Evidence Manifest

> 这是与运行记录分离的冻结对象。用项目事实替换全部占位值后，按项目规定的规范化方法计算摘要并冻结；
> 后续 run、receipt 和 handoff 只能引用它。内容变化必须创建新 manifest，并通过 `supersedes` 保留关系。

## Frozen Manifest

```json
{
  "schemaVersion": 1,
  "manifestId": "{{REQUIRED}}",
  "manifestVersion": "{{REQUIRED}}",
  "canonicalDigest": {
    "algorithm": "sha256",
    "value": "{{REQUIRED}}"
  },
  "digestScope": ["manifestId", "manifestVersion", "frozenAt", "supersedes", "payloads"],
  "canonicalization": "utf8-json-sort-keys-compact-v1",
  "frozenAt": "{{REQUIRED}}",
  "supersedes": null,
  "payloads": [
    {
      "role": "{{REQUIRED}}",
      "identity": "{{REQUIRED}}",
      "digest": "{{REQUIRED}}",
      "sizeBytes": 0,
      "environment": "{{REQUIRED}}"
    }
  ]
}
```

`utf8-json-sort-keys-compact-v1` 表示：仅选择 `digestScope` 列出的字段组成对象，以 UTF-8 编码 JSON，
键按字典序排列、保留非 ASCII 字符，并使用无额外空格的 `,` 与 `:` 分隔符；随后计算 SHA-256。摘要
不包含 `canonicalDigest`、`digestScope`、`canonicalization` 或解释性 Markdown，避免自引用。

`payloads` 必须覆盖所有可能改变归因的源码 revision、runtime payload、配置/签名、设备/OS/环境及
数据/fixture/model。零值大小只允许载荷本身确实为空；不得把未知大小表示成零。
