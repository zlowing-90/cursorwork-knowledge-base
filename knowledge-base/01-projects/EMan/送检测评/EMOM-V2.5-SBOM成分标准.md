---
title: 益模 EMOM 制造运营管理软件 V2.5 SBOM 成分标准
category: projects
date: 2026-11-26
author: 张力
tags: [EMan, EMOM, SBOM, 开源组件]
extract-method: 金字塔原理
source: E:\sbcp\标准-益模EMOM制造运营管理软件-V2.5-武汉益模科技股份有限公司.json
status: active
---

# 益模 EMOM 制造运营管理软件 V2.5 SBOM 成分标准

**这份 JSON 是 2025-05-13 的 EMOM V2.5 成分底账：DP-SBOM-1.0，387 个组件，主栈仍是 Spring Boot 2.1.0，不能当作 2026 年 V6.0 送检 SBOM。**

提炼方法：金字塔原理。

## 文档头

| 字段 | 值 |
|------|-----|
| documentName | 益模EMOM制造运营管理软件 |
| 文件名中的产品版本 | V2.5 |
| documentVersion | 1.0.0 |
| timestamp | 2025-05-13T18:49:25CST |
| bomFormat | DP-SBOM-1.0 |
| tool | xmsca |
| bomType | OTHER |
| 组件条数 | 387 |
| 去重后的组件名 | 380 |

结构只有 `documentBasicInfo` 和 `softwareCompositionInfo`。后者含 `components` 与 `dependencies`。组件标识是 Maven PURL。

## 许可证分布

| 许可证 | 组件数 |
|--------|--------|
| Apache-2.0 | 250 |
| 空 | 55 |
| MIT | 23 |
| EL-2.0 | 18 |
| LGPL-2.0-or-later | 4 |
| BSD-3-Clause | 4 |
| MPL-2.0 | 4 |
| 其余（含 GPL、AGPL、EPL、LGPL、MPL 旧版） | 各 1–3 |

空许可证 55 条，申报时需要补，否则和后来 CNAS「SBOM 与工具结果不一致」是同一类问题。

强 copyleft / 弱 copyleft 里需要点名的坐标：

| 许可证 | 组件 |
|--------|------|
| AGPL-3.0-only | `com.itextpdf:itextpdf@5.5.13` |
| GPL-2.0-only | `mysql:mysql-connector-java@8.0.13`、`javax.annotation:javax.annotation-api@1.3.2` |
| LGPL-2.x | `logback-core@1.2.3`、`logback-classic@1.2.3`、`jxl@2.6.10`、`jfreechart@1.0.19`、`jcommon@1.0.23`、`mariadb-java-client@2.3.0`、`jasperreports@6.7.0`、`jcifs@1.3.3`、`mchange-commons-java@0.2.11`、`stax-api@1.0-2`、`annotations@2.0.1` |

V6.0 的 11 月 26 日扫描里，iText 仍是 AGPL，MySQL 驱动和 Elasticsearch（SSPL）仍在高风险列。这份 2025 年标准已经标出同类风险，后续送检不是新出现的协议问题。

## 和 V6.0 送检的差异

这份底账里的平台版本是 Spring Boot `2.1.0.RELEASE`、Spring Web `5.1.2`、Netty `4.1.29`、Elasticsearch `7.14.0`、Druid `1.1.24`。自有模块版本写的是 `6.0.0`（如 `eman-integrationmng-service`、`eman-designmng-model`），产品名却是 EMOM V2.5。版本号体系本身就不统一，引用时要同时写产品名和 documentVersion。

V6.0 CNAS 组件清单中的 Spring Boot 已是 3.4.4 一带。比较成分时按「2025-05 EMOM SBOM」和「2026-11 V6.0 送检」两列对照，不要合并成一张清单。
