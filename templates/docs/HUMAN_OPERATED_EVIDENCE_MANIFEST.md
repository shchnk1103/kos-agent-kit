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
  "digestScope": "canonical JSON of manifestId, manifestVersion, frozenAt, supersedes and payloads; excludes canonicalDigest and explanatory Markdown",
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

`payloads` 必须覆盖所有可能改变归因的源码 revision、runtime payload、配置/签名、设备/OS/环境及
数据/fixture/model。零值大小只允许载荷本身确实为空；不得把未知大小表示成零。
