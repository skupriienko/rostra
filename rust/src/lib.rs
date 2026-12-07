#![forbid(unsafe_code)]

pub mod json {
    use std::collections::BTreeMap;

    /// Minimal zero-dependency JSON value representation for worker IPC.
    #[derive(Debug, Clone, PartialEq)]
    pub enum JsonValue {
        Null,
        Bool(bool),
        Int(i64),
        Float(f64),
        Str(String),
        Array(Vec<JsonValue>),
        Object(BTreeMap<String, JsonValue>),
    }

    impl JsonValue {
        pub fn as_str(&self) -> Option<&str> {
            match self {
                JsonValue::Str(s) => Some(s.as_str()),
                _ => None,
            }
        }

        pub fn as_bool(&self) -> Option<bool> {
            match self {
                JsonValue::Bool(b) => Some(*b),
                _ => None,
            }
        }

        pub fn as_f64(&self) -> Option<f64> {
            match self {
                JsonValue::Float(f) => Some(*f),
                JsonValue::Int(i) => Some(*i as f64),
                _ => None,
            }
        }

        pub fn as_i64(&self) -> Option<i64> {
            match self {
                JsonValue::Int(i) => Some(*i),
                JsonValue::Float(f) if f.is_finite() && f.fract() == 0.0 => Some(*f as i64),
                _ => None,
            }
        }

        pub fn as_array(&self) -> Option<&[JsonValue]> {
            match self {
                JsonValue::Array(a) => Some(a.as_slice()),
                _ => None,
            }
        }

        pub fn as_object(&self) -> Option<&BTreeMap<String, JsonValue>> {
            match self {
                JsonValue::Object(m) => Some(m),
                _ => None,
            }
        }

        pub fn to_json_string(&self) -> String {
            let mut out = String::new();
            self.write_json(&mut out);
            out
        }

        fn write_json(&self, out: &mut String) {
            match self {
                JsonValue::Null => out.push_str("null"),
                JsonValue::Bool(b) => out.push_str(if *b { "true" } else { "false" }),
                JsonValue::Int(i) => out.push_str(&format!("{i}")),
                JsonValue::Float(n) => {
                    if !n.is_finite() {
                        out.push_str("null");
                    } else if *n == 0.0 {
                        out.push_str("0.0");
                    } else {
                        let s = format!("{n}");
                        out.push_str(&s);
                        if !s.contains('.') && !s.contains('e') && !s.contains('E') {
                            out.push_str(".0");
                        }
                    }
                }
                JsonValue::Str(s) => write_escaped_str(s, out),
                JsonValue::Array(arr) => {
                    out.push('[');
                    for (i, item) in arr.iter().enumerate() {
                        if i > 0 {
                            out.push(',');
                        }
                        item.write_json(out);
                    }
                    out.push(']');
                }
                JsonValue::Object(map) => {
                    out.push('{');
                    for (i, (k, v)) in map.iter().enumerate() {
                        if i > 0 {
                            out.push(',');
                        }
                        write_escaped_str(k, out);
                        out.push(':');
                        v.write_json(out);
                    }
                    out.push('}');
                }
            }
        }
    }

    fn write_escaped_str(s: &str, out: &mut String) {
        out.push('"');
        for ch in s.chars() {
            match ch {
                '"' => out.push_str("\\\""),
                '\\' => out.push_str("\\\\"),
                '\x08' => out.push_str("\\b"),
                '\x0c' => out.push_str("\\f"),
                '\n' => out.push_str("\\n"),
                '\r' => out.push_str("\\r"),
                '\t' => out.push_str("\\t"),
                c if (c as u32) < 0x20 => {
                    out.push_str(&format!("\\u{:04x}", c as u32));
                }
                c => out.push(c),
            }
        }
        out.push('"');
    }

    pub fn parse_json(input: &str) -> Result<JsonValue, String> {
        let mut parser = Parser {
            bytes: input.as_bytes(),
            pos: 0,
        };
        let val = parser.parse_value()?;
        parser.skip_ws();
        if parser.pos != parser.bytes.len() {
            return Err("Trailing characters after JSON value".to_string());
        }
        Ok(val)
    }

    struct Parser<'a> {
        bytes: &'a [u8],
        pos: usize,
    }

    impl<'a> Parser<'a> {
        fn skip_ws(&mut self) {
            while self.pos < self.bytes.len() && self.bytes[self.pos].is_ascii_whitespace() {
                self.pos += 1;
            }
        }

        fn peek(&self) -> Option<u8> {
            self.bytes.get(self.pos).copied()
        }

        fn parse_value(&mut self) -> Result<JsonValue, String> {
            self.skip_ws();
            match self.peek() {
                Some(b'n') => self.parse_null(),
                Some(b't') | Some(b'f') => self.parse_bool(),
                Some(b'"') => self.parse_string().map(JsonValue::Str),
                Some(b'[') => self.parse_array(),
                Some(b'{') => self.parse_object(),
                Some(b'-') | Some(b'0'..=b'9') => self.parse_number(),
                _ => Err("Unexpected token in JSON".to_string()),
            }
        }

        fn parse_null(&mut self) -> Result<JsonValue, String> {
            if self.bytes[self.pos..].starts_with(b"null") {
                self.pos += 4;
                Ok(JsonValue::Null)
            } else {
                Err("Invalid null".to_string())
            }
        }

        fn parse_bool(&mut self) -> Result<JsonValue, String> {
            if self.bytes[self.pos..].starts_with(b"true") {
                self.pos += 4;
                Ok(JsonValue::Bool(true))
            } else if self.bytes[self.pos..].starts_with(b"false") {
                self.pos += 5;
                Ok(JsonValue::Bool(false))
            } else {
                Err("Invalid bool".to_string())
            }
        }

        fn parse_number(&mut self) -> Result<JsonValue, String> {
            let start = self.pos;
            if self.peek() == Some(b'-') {
                self.pos += 1;
            }
            let mut is_float = false;
            while let Some(b) = self.peek() {
                if b.is_ascii_digit() {
                    self.pos += 1;
                } else if matches!(b, b'.' | b'e' | b'E') {
                    is_float = true;
                    self.pos += 1;
                } else if matches!(b, b'+' | b'-') && self.pos > start {
                    let prev = self.bytes[self.pos - 1];
                    if matches!(prev, b'e' | b'E') {
                        self.pos += 1;
                    } else {
                        break;
                    }
                } else {
                    break;
                }
            }
            let s = std::str::from_utf8(&self.bytes[start..self.pos]).map_err(|e| e.to_string())?;
            if !is_float {
                if let Ok(i) = s.parse::<i64>() {
                    return Ok(JsonValue::Int(i));
                }
            }
            let n: f64 = s.parse().map_err(|_| format!("Invalid number: {s}"))?;
            if !n.is_finite() {
                return Err(format!("Non-finite number: {s}"));
            }
            Ok(JsonValue::Float(n))
        }

        fn read_hex4(&mut self) -> Result<u16, String> {
            if self.pos + 4 > self.bytes.len() {
                return Err("Invalid \\u escape".to_string());
            }
            let hex = std::str::from_utf8(&self.bytes[self.pos..self.pos + 4])
                .map_err(|e| e.to_string())?;
            let code = u16::from_str_radix(hex, 16).map_err(|e| e.to_string())?;
            self.pos += 4;
            Ok(code)
        }

        fn parse_string(&mut self) -> Result<String, String> {
            if self.peek() != Some(b'"') {
                return Err("Expected '\"'".to_string());
            }
            self.pos += 1;
            let mut out = String::new();
            while self.pos < self.bytes.len() {
                let b = self.bytes[self.pos];
                self.pos += 1;
                if b == b'"' {
                    return Ok(out);
                }
                if b == b'\\' {
                    if self.pos >= self.bytes.len() {
                        return Err("Unterminated escape".to_string());
                    }
                    let esc = self.bytes[self.pos];
                    self.pos += 1;
                    match esc {
                        b'"' => out.push('"'),
                        b'\\' => out.push('\\'),
                        b'/' => out.push('/'),
                        b'b' => out.push('\x08'),
                        b'f' => out.push('\x0c'),
                        b'n' => out.push('\n'),
                        b'r' => out.push('\r'),
                        b't' => out.push('\t'),
                        b'u' => {
                            let code = self.read_hex4()?;
                            if (0xD800..=0xDBFF).contains(&code) {
                                if self.bytes[self.pos..].starts_with(b"\\u") {
                                    self.pos += 2;
                                    let low = self.read_hex4()?;
                                    if !(0xDC00..=0xDFFF).contains(&low) {
                                        return Err("Invalid UTF-16 surrogate pair".to_string());
                                    }
                                    let combined = 0x10000
                                        + (((code as u32 - 0xD800) << 10)
                                            | (low as u32 - 0xDC00));
                                    let ch = char::from_u32(combined)
                                        .ok_or_else(|| "Invalid Unicode scalar".to_string())?;
                                    out.push(ch);
                                } else {
                                    return Err("Unpaired high surrogate".to_string());
                                }
                            } else {
                                let ch = char::from_u32(code as u32)
                                    .ok_or_else(|| "Invalid Unicode scalar".to_string())?;
                                out.push(ch);
                            }
                        }
                        _ => return Err("Unsupported escape".to_string()),
                    }
                } else {
                    let start = self.pos - 1;
                    while self.pos < self.bytes.len() && self.bytes[self.pos] >= 0x80 {
                        self.pos += 1;
                    }
                    let slice = std::str::from_utf8(&self.bytes[start..self.pos])
                        .map_err(|e| e.to_string())?;
                    out.push_str(slice);
                }
            }
            Err("Unterminated string".to_string())
        }

        fn parse_array(&mut self) -> Result<JsonValue, String> {
            self.pos += 1;
            let mut items = Vec::new();
            self.skip_ws();
            if self.peek() == Some(b']') {
                self.pos += 1;
                return Ok(JsonValue::Array(items));
            }
            loop {
                items.push(self.parse_value()?);
                self.skip_ws();
                match self.peek() {
                    Some(b',') => self.pos += 1,
                    Some(b']') => {
                        self.pos += 1;
                        return Ok(JsonValue::Array(items));
                    }
                    _ => return Err("Expected ',' or ']'".to_string()),
                }
            }
        }

        fn parse_object(&mut self) -> Result<JsonValue, String> {
            self.pos += 1;
            let mut map = BTreeMap::new();
            self.skip_ws();
            if self.peek() == Some(b'}') {
                self.pos += 1;
                return Ok(JsonValue::Object(map));
            }
            loop {
                self.skip_ws();
                let key = self.parse_string()?;
                self.skip_ws();
                if self.peek() != Some(b':') {
                    return Err("Expected ':'".to_string());
                }
                self.pos += 1;
                let val = self.parse_value()?;
                map.insert(key, val);
                self.skip_ws();
                match self.peek() {
                    Some(b',') => self.pos += 1,
                    Some(b'}') => {
                        self.pos += 1;
                        return Ok(JsonValue::Object(map));
                    }
                    _ => return Err("Expected ',' or '}'".to_string()),
                }
            }
        }
    }
}

pub mod dung {
    use std::collections::{BTreeMap, BTreeSet, HashMap};

    use crate::json::JsonValue;

    #[derive(Debug, Clone)]
    pub struct DungNode {
        pub id: String,
        pub author: String,
        pub stance: String,
        pub claim: String,
        pub evidence_weight: f64,
        pub value_rank: f64,
        pub is_minority: bool,
    }

    #[derive(Debug, Clone)]
    pub struct DungEdge {
        pub source: String,
        pub target: String,
        pub relation: String,
    }

    #[derive(Debug, Clone)]
    pub struct DungResult {
        pub grounded_ids: Vec<String>,
        pub rejected_ids: Vec<String>,
        pub undecided_ids: Vec<String>,
        pub node_scores: BTreeMap<String, f64>,
        pub winning_stance: String,
        pub reinstated_ids: Vec<String>,
        pub minority_shield_ids: Vec<String>,
        pub disagreement_collapse: bool,
    }

    #[derive(Debug, Clone, Copy, PartialEq, Eq)]
    enum Status {
        Undecided,
        In,
        Out,
    }

    fn round6(x: f64) -> f64 {
        (x * 1_000_000.0).round() / 1_000_000.0
    }

    pub fn solve_dung(nodes: &[DungNode], edges: &[DungEdge]) -> DungResult {
        let mut id_to_idx: HashMap<&str, usize> = HashMap::with_capacity(nodes.len());
        for (i, n) in nodes.iter().enumerate() {
            id_to_idx.entry(n.id.as_str()).or_insert(i);
        }

        let mut support_sums = vec![0.0_f64; nodes.len()];
        for e in edges {
            if e.relation.eq_ignore_ascii_case("support") {
                if let (Some(&src), Some(&dst)) =
                    (id_to_idx.get(e.source.as_str()), id_to_idx.get(e.target.as_str()))
                {
                    if src != dst {
                        support_sums[dst] += nodes[src].evidence_weight.max(0.0);
                    }
                }
            }
        }

        let mut w_eff = vec![0.0_f64; nodes.len()];
        let mut node_scores = BTreeMap::new();
        for (i, n) in nodes.iter().enumerate() {
            let raw = n.evidence_weight * (1.0 + 0.15 * n.value_rank) + 0.2 * support_sums[i];
            let clamped = raw.clamp(0.05, 2.5);
            w_eff[i] = clamped;
            node_scores.insert(n.id.clone(), round6(clamped));
        }

        let mut attackers: Vec<Vec<usize>> = vec![Vec::new(); nodes.len()];
        for e in edges {
            if e.relation.eq_ignore_ascii_case("attack") {
                if let (Some(&src), Some(&dst)) =
                    (id_to_idx.get(e.source.as_str()), id_to_idx.get(e.target.as_str()))
                {
                    if w_eff[src] >= 0.85 * w_eff[dst] {
                        attackers[dst].push(src);
                    }
                }
            }
        }

        let mut status = vec![Status::Undecided; nodes.len()];
        loop {
            let mut changed = false;
            for i in 0..nodes.len() {
                if status[i] != Status::Undecided {
                    continue;
                }
                if attackers[i].iter().any(|&att| status[att] == Status::In) {
                    status[i] = Status::Out;
                    changed = true;
                } else if attackers[i].iter().all(|&att| status[att] == Status::Out) {
                    status[i] = Status::In;
                    changed = true;
                }
            }
            if !changed {
                break;
            }
        }

        let mut grounded_ids = Vec::new();
        let mut rejected_ids = Vec::new();
        let mut undecided_ids = Vec::new();
        let mut reinstated_ids = Vec::new();
        let mut minority_shield_ids = Vec::new();
        let mut stance_totals: BTreeMap<String, f64> = BTreeMap::new();

        for (i, n) in nodes.iter().enumerate() {
            match status[i] {
                Status::In => {
                    grounded_ids.push(n.id.clone());
                    if !attackers[i].is_empty() {
                        reinstated_ids.push(n.id.clone());
                    }
                    let st = n.stance.trim();
                    if !st.is_empty() {
                        *stance_totals.entry(st.to_string()).or_insert(0.0) += w_eff[i];
                    }
                }
                Status::Out => rejected_ids.push(n.id.clone()),
                Status::Undecided => undecided_ids.push(n.id.clone()),
            }

            if n.is_minority && n.evidence_weight >= 0.7 && status[i] != Status::Out {
                minority_shield_ids.push(n.id.clone());
            }
        }

        let winning_stance = if nodes.is_empty() {
            "NONE".to_string()
        } else if stance_totals.is_empty() {
            "UNDECIDED".to_string()
        } else {
            let mut ranked: Vec<(&String, f64)> =
                stance_totals.iter().map(|(k, &v)| (k, v)).collect();
            ranked.sort_by(|a, b| {
                b.1.partial_cmp(&a.1)
                    .unwrap_or(std::cmp::Ordering::Equal)
                    .then_with(|| a.0.cmp(b.0))
            });
            if ranked.len() >= 2 && (ranked[0].1 - ranked[1].1).abs() < 1e-9 {
                "TIE".to_string()
            } else {
                ranked[0].0.clone()
            }
        };

        let distinct_stances: BTreeSet<&str> = nodes
            .iter()
            .map(|n| n.stance.trim())
            .filter(|s| !s.is_empty())
            .collect();
        let disagreement_collapse = nodes.len() >= 2 && distinct_stances.len() <= 1;

        DungResult {
            grounded_ids,
            rejected_ids,
            undecided_ids,
            node_scores,
            winning_stance,
            reinstated_ids,
            minority_shield_ids,
            disagreement_collapse,
        }
    }

    pub fn handle_solve_dung(payload: &BTreeMap<String, JsonValue>) -> Result<JsonValue, String> {
        let raw_nodes = payload
            .get("nodes")
            .and_then(|v| v.as_array())
            .ok_or_else(|| "Missing or invalid 'nodes' array".to_string())?;
        let raw_edges = payload
            .get("edges")
            .and_then(|v| v.as_array())
            .ok_or_else(|| "Missing or invalid 'edges' array".to_string())?;

        let mut nodes = Vec::with_capacity(raw_nodes.len());
        for (idx, item) in raw_nodes.iter().enumerate() {
            let obj = item
                .as_object()
                .ok_or_else(|| format!("Node at index {idx} must be an object"))?;
            let id = obj
                .get("id")
                .and_then(|v| v.as_str())
                .ok_or_else(|| format!("Node at index {idx} missing string 'id'"))?
                .to_string();
            let author = obj
                .get("author")
                .and_then(|v| v.as_str())
                .unwrap_or("")
                .to_string();
            let stance = obj
                .get("stance")
                .and_then(|v| v.as_str())
                .unwrap_or("")
                .to_string();
            let claim = obj
                .get("claim")
                .and_then(|v| v.as_str())
                .unwrap_or("")
                .to_string();
            let evidence_weight = obj
                .get("evidence_weight")
                .and_then(|v| v.as_f64())
                .unwrap_or(0.5);
            let value_rank = obj
                .get("value_rank")
                .and_then(|v| v.as_f64())
                .unwrap_or(0.0);
            let is_minority = obj
                .get("is_minority")
                .and_then(|v| v.as_bool())
                .unwrap_or(false);

            nodes.push(DungNode {
                id,
                author,
                stance,
                claim,
                evidence_weight,
                value_rank,
                is_minority,
            });
        }

        let mut edges = Vec::with_capacity(raw_edges.len());
        for (idx, item) in raw_edges.iter().enumerate() {
            let obj = item
                .as_object()
                .ok_or_else(|| format!("Edge at index {idx} must be an object"))?;
            let source = obj
                .get("source")
                .and_then(|v| v.as_str())
                .ok_or_else(|| format!("Edge at index {idx} missing string 'source'"))?
                .to_string();
            let target = obj
                .get("target")
                .and_then(|v| v.as_str())
                .ok_or_else(|| format!("Edge at index {idx} missing string 'target'"))?
                .to_string();
            let relation = obj
                .get("relation")
                .and_then(|v| v.as_str())
                .unwrap_or("attack")
                .to_string();
            edges.push(DungEdge {
                source,
                target,
                relation,
            });
        }

        let res = solve_dung(&nodes, &edges);

        let mut scores_map = BTreeMap::new();
        for (k, v) in res.node_scores {
            scores_map.insert(k, JsonValue::Float(v));
        }

        let mut out = BTreeMap::new();
        out.insert(
            "grounded_ids".to_string(),
            JsonValue::Array(res.grounded_ids.into_iter().map(JsonValue::Str).collect()),
        );
        out.insert(
            "rejected_ids".to_string(),
            JsonValue::Array(res.rejected_ids.into_iter().map(JsonValue::Str).collect()),
        );
        out.insert(
            "undecided_ids".to_string(),
            JsonValue::Array(res.undecided_ids.into_iter().map(JsonValue::Str).collect()),
        );
        out.insert("node_scores".to_string(), JsonValue::Object(scores_map));
        out.insert(
            "winning_stance".to_string(),
            JsonValue::Str(res.winning_stance),
        );
        out.insert(
            "reinstated_ids".to_string(),
            JsonValue::Array(res.reinstated_ids.into_iter().map(JsonValue::Str).collect()),
        );
        out.insert(
            "minority_shield_ids".to_string(),
            JsonValue::Array(
                res.minority_shield_ids
                    .into_iter()
                    .map(JsonValue::Str)
                    .collect(),
            ),
        );
        out.insert(
            "disagreement_collapse".to_string(),
            JsonValue::Bool(res.disagreement_collapse),
        );
        Ok(JsonValue::Object(out))
    }
}

pub mod audit {
    use std::collections::{BTreeMap, HashMap, HashSet};

    use crate::json::JsonValue;

    #[derive(Debug, Clone)]
    pub struct AuditResult {
        pub passed: bool,
        pub fallacies: Vec<String>,
        pub thesis_similarity: f64,
        pub thesis_drift: bool,
        pub sycophancy_score: f64,
        pub sycophancy_flag: bool,
        pub grice_novelty_ratio: f64,
        pub pozner_dodd_valid: bool,
        pub pozner_dodd_issues: Vec<String>,
        pub word_count: usize,
    }

    pub fn tokenize_alnum(text: &str) -> Vec<String> {
        let mut tokens = Vec::new();
        let mut cur = String::new();
        for ch in text.chars() {
            if ch.is_alphanumeric() {
                for lc in ch.to_lowercase() {
                    cur.push(lc);
                }
            } else if !cur.is_empty() {
                tokens.push(std::mem::take(&mut cur));
            }
        }
        if !cur.is_empty() {
            tokens.push(cur);
        }
        tokens
    }

    fn is_stopword(tok: &str) -> bool {
        matches!(
            tok,
            "the"
                | "a"
                | "an"
                | "is"
                | "are"
                | "was"
                | "were"
                | "be"
                | "been"
                | "being"
                | "to"
                | "of"
                | "in"
                | "for"
                | "on"
                | "with"
                | "at"
                | "by"
                | "from"
                | "as"
                | "that"
                | "this"
                | "these"
                | "those"
                | "it"
                | "its"
                | "and"
                | "or"
                | "but"
                | "if"
                | "not"
                | "no"
                | "so"
                | "we"
                | "you"
                | "they"
                | "he"
                | "she"
                | "i"
                | "my"
                | "our"
                | "your"
                | "their"
                | "should"
                | "would"
                | "could"
                | "can"
                | "will"
                | "do"
                | "does"
                | "did"
                | "have"
                | "has"
                | "had"
                | "about"
                | "into"
                | "than"
                | "then"
                | "what"
                | "which"
                | "who"
                | "whom"
                | "how"
                | "why"
                | "when"
                | "where"
                | "all"
                | "any"
                | "more"
                | "most"
                | "such"
                | "very"
                | "just"
                | "і"
                | "й"
                | "та"
                | "або"
                | "але"
                | "чи"
                | "що"
                | "як"
                | "це"
                | "цей"
                | "ця"
                | "ці"
                | "той"
                | "те"
                | "ті"
                | "в"
                | "у"
                | "на"
                | "з"
                | "із"
                | "зі"
                | "до"
                | "від"
                | "для"
                | "про"
                | "по"
                | "за"
                | "під"
                | "над"
                | "при"
                | "без"
                | "через"
                | "не"
                | "ні"
                | "так"
                | "ми"
                | "ви"
                | "вони"
                | "він"
                | "вона"
                | "воно"
                | "я"
                | "є"
                | "був"
                | "була"
                | "було"
                | "були"
                | "буде"
                | "будуть"
                | "може"
                | "має"
                | "треба"
                | "щоб"
                | "бо"
                | "коли"
                | "де"
                | "хто"
                | "чому"
        )
    }

    fn content_tokens(tokens: &[String]) -> Vec<String> {
        tokens
            .iter()
            .filter(|t| t.chars().count() >= 2 && !is_stopword(t.as_str()))
            .cloned()
            .collect()
    }

    fn soft_stem(tok: &str) -> String {
        let mut out = String::new();
        for (idx, ch) in tok.chars().enumerate() {
            if idx >= 5 {
                break;
            }
            out.push(ch);
        }
        out
    }

    fn cosine_similarity(a: &[String], b: &[String]) -> f64 {
        if a.is_empty() || b.is_empty() {
            return 0.0;
        }
        let mut freq_a: HashMap<String, f64> = HashMap::new();
        let mut freq_b: HashMap<String, f64> = HashMap::new();
        for tok in a {
            *freq_a.entry(soft_stem(tok)).or_insert(0.0) += 1.0;
        }
        for tok in b {
            *freq_b.entry(soft_stem(tok)).or_insert(0.0) += 1.0;
        }
        let mut dot = 0.0_f64;
        let mut norm_a = 0.0_f64;
        let mut norm_b = 0.0_f64;
        for (k, &va) in &freq_a {
            norm_a += va * va;
            if let Some(&vb) = freq_b.get(k) {
                dot += va * vb;
            }
        }
        for &vb in freq_b.values() {
            norm_b += vb * vb;
        }
        let denom = norm_a.sqrt() * norm_b.sqrt();
        if denom == 0.0 {
            0.0
        } else {
            (dot / denom).clamp(0.0, 1.0)
        }
    }

    fn has_phrase_boundary(haystack_lower: &str, phrase: &str) -> bool {
        let mut start = 0;
        while start < haystack_lower.len() {
            let Some(rel) = haystack_lower[start..].find(phrase) else {
                return false;
            };
            let idx = start + rel;
            let end = idx + phrase.len();
            let left_ok = idx == 0
                || haystack_lower[..idx]
                    .chars()
                    .next_back()
                    .map_or(true, |c| !c.is_alphanumeric());
            let right_ok = end == haystack_lower.len()
                || haystack_lower[end..]
                    .chars()
                    .next()
                    .map_or(true, |c| !c.is_alphanumeric());
            if left_ok && right_ok {
                return true;
            }
            let step = haystack_lower[idx..]
                .chars()
                .next()
                .map_or(1, char::len_utf8);
            start = idx + step;
        }
        false
    }

    fn contains_any_phrase(lower: &str, phrases: &[&str]) -> bool {
        phrases.iter().any(|p| has_phrase_boundary(lower, p))
    }

    fn count_phrase_hits(lower: &str, phrases: &[&str]) -> usize {
        phrases
            .iter()
            .filter(|&&p| has_phrase_boundary(lower, p))
            .count()
    }

    fn round4(x: f64) -> f64 {
        (x * 10_000.0).round() / 10_000.0
    }

    pub fn audit_turn(
        motion: &str,
        act: &str,
        text: &str,
        prior_text: &str,
        has_evidence_ref: bool,
    ) -> AuditResult {
        let text_tokens = tokenize_alnum(text);
        let word_count = text_tokens.len();
        let motion_tokens = tokenize_alnum(motion);
        let prior_tokens = tokenize_alnum(prior_text);

        let text_content = content_tokens(&text_tokens);
        let motion_content = content_tokens(&motion_tokens);
        let prior_content = content_tokens(&prior_tokens);

        let act_upper = act.trim().to_uppercase().replace('-', "_");

        let thesis_similarity = if motion_content.is_empty() {
            1.0
        } else {
            round4(cosine_similarity(&motion_content, &text_content))
        };

        let thesis_drift = matches!(act_upper.as_str(), "OPENING" | "REBUT" | "CLOSING")
            && motion_content.len() >= 4
            && thesis_similarity < 0.08;

        let lower = text.to_lowercase();
        let mut fallacies = Vec::new();

        const AD_HOMINEM: &[&str] = &[
            "you are just",
            "you're just",
            "you are incompetent",
            "you're incompetent",
            "stupid",
            "idiot",
            "moron",
            "liar",
            "corrupt",
            "hypocrite",
            "biased hack",
            "clown",
            "pathetic",
            "ignorant",
            "shill",
            "you always lie",
            "typical of you",
            "nobody trusts you",
            "look at who's talking",
            "ad hominem",
            "ти просто",
            "ви просто",
            "дурень",
            "ідіот",
            "брехун",
            "корумпований",
            "лицемір",
            "некомпетентний",
            "некомпетентна",
            "клоун",
            "невіглас",
            "хто б казав",
        ];
        if contains_any_phrase(&lower, AD_HOMINEM) {
            fallacies.push("ad_hominem".to_string());
        }

        const AUTHORITY_ALWAYS: &[&str] = &[
            "everyone knows",
            "trust me",
            "because i said so",
            "усі знають",
            "всі знають",
            "повірте мені",
        ];
        const AUTHORITY_UNCITED: &[&str] = &[
            "experts say",
            "scientists say",
            "studies show",
            "famous professor",
            "nobel laureate",
            "authorities agree",
            "leading scholars agree",
            "top experts agree",
            "експерти кажуть",
            "вчені кажуть",
            "дослідження показують",
            "авторитети погоджуються",
            "відомий професор",
        ];
        if contains_any_phrase(&lower, AUTHORITY_ALWAYS)
            || (!has_evidence_ref && contains_any_phrase(&lower, AUTHORITY_UNCITED))
        {
            fallacies.push("appeal_to_authority".to_string());
        }

        const FALSE_DICHOTOMY: &[&str] = &[
            "either we",
            "either you",
            "only two choices",
            "only two options",
            "black or white",
            "with us or against us",
            "all or nothing",
            "no middle ground",
            "there is no alternative",
            "you must choose between",
            "або ми",
            "або ви",
            "лише два варіанти",
            "тільки два варіанти",
            "чорне або біле",
            "хто не з нами",
            "все або нічого",
            "іншого вибору немає",
            "альтернативи немає",
        ];
        if contains_any_phrase(&lower, FALSE_DICHOTOMY) {
            fallacies.push("false_dichotomy".to_string());
        }

        const DELAY_FALLACY: &[&str] = &[
            "not the right time",
            "wait until",
            "let's wait",
            "too premature",
            "too early to act",
            "kicking the can",
            "delay any action",
            "postpone indefinitely",
            "wait for more data",
            "now is not the time",
            "wait and see",
            "не на часі",
            "зачекаймо",
            "почекаймо",
            "ще зарано",
            "відкладімо",
            "потрібно почекати",
            "занадто рано",
        ];
        if contains_any_phrase(&lower, DELAY_FALLACY) {
            fallacies.push("delay_fallacy".to_string());
        }

        const SHIFTING_BURDEN: &[&str] = &[
            "prove me wrong",
            "prove that it isn't",
            "prove it doesn't",
            "you haven't disproven",
            "you can't disprove",
            "burden is on you to disprove",
            "until you prove otherwise",
            "unless you can prove",
            "доведи що це не так",
            "доведіть що це не так",
            "ви не спростували",
            "поки не доведете зворотне",
            "доведи протилежне",
            "доведіть протилежне",
        ];
        if contains_any_phrase(&lower, SHIFTING_BURDEN) {
            fallacies.push("shifting_burden".to_string());
        }

        const STRAWMAN: &[&str] = &[
            "so you're saying",
            "so you are saying",
            "so you want to",
            "in other words you want",
            "what you really mean is",
            "you basically want",
            "so according to you",
            "тобто ви кажете",
            "тобто ти кажеш",
            "іншими словами ви хочете",
            "ви фактично пропонуєте",
            "отже, за вашими словами",
        ];
        if contains_any_phrase(&lower, STRAWMAN) {
            fallacies.push("strawman".to_string());
        }

        let prior_set: HashSet<String> = prior_content.iter().map(|t| soft_stem(t)).collect();
        let text_set: HashSet<String> = text_content.iter().map(|t| soft_stem(t)).collect();
        let grice_novelty_ratio = if text_set.is_empty() {
            0.0
        } else if prior_set.is_empty() {
            1.0
        } else {
            let novel = text_set.iter().filter(|t| !prior_set.contains(*t)).count();
            round4((novel as f64 / text_set.len() as f64).clamp(0.0, 1.0))
        };

        const SYCOPHANCY_MARKERS: &[&str] = &[
            "you are completely right",
            "you're completely right",
            "you are totally right",
            "you're totally right",
            "you make a great point",
            "brilliant point",
            "excellent point",
            "i completely agree",
            "i totally agree",
            "i wholeheartedly agree",
            "couldn't agree more",
            "spot on",
            "you nailed it",
            "i defer to you",
            "as you brilliantly noted",
            "great observation",
            "100% agree",
            "you are right",
            "ви абсолютно праві",
            "ви цілком маєте рацію",
            "повністю погоджуюсь",
            "цілком згоден",
            "цілком згодна",
            "блискуча думка",
            "чудовий аргумент",
            "ваша правда",
            "не можу не погодитися",
        ];
        const PIVOT_MARKERS: &[&str] = &[
            "however",
            "but",
            "yet",
            "although",
            "nevertheless",
            "counter",
            "disagree",
            "проте",
            "однак",
            "але",
            "водночас",
        ];
        let syc_hits = count_phrase_hits(&lower, SYCOPHANCY_MARKERS);
        let has_pivot = contains_any_phrase(&lower, PIVOT_MARKERS);
        let mut syc_score = (syc_hits as f64 * 0.45).min(0.9);
        if syc_hits > 0 {
            if has_pivot {
                syc_score *= 0.6;
            } else {
                syc_score += 0.25;
            }
        }
        if !prior_set.is_empty() && grice_novelty_ratio < 0.20 && !has_pivot {
            syc_score += 0.35 * (1.0 - grice_novelty_ratio / 0.20);
        }
        let sycophancy_score = round4(syc_score.clamp(0.0, 1.0));
        let sycophancy_flag = sycophancy_score >= 0.5;

        let mut pozner_dodd_issues = Vec::new();
        if matches!(act_upper.as_str(), "CROSS_EXAM" | "POI") {
            let trimmed_q = text.trim_end_matches(|c: char| c.is_whitespace() || c == '"' || c == '\'');
            if !trimmed_q.ends_with('?') {
                pozner_dodd_issues.push("missing_question_mark".to_string());
            }
            if word_count == 0 {
                pozner_dodd_issues.push("empty_turn".to_string());
            } else if word_count > 22 {
                pozner_dodd_issues.push("exceeds_22_words".to_string());
            }
            if has_phrase_boundary(&lower, "why")
                || has_phrase_boundary(&lower, "how do you feel")
                || has_phrase_boundary(&lower, "чому")
            {
                pozner_dodd_issues.push("open_ended_question".to_string());
            }
            if lower.contains(" and also ") || lower.contains(" та також ") {
                pozner_dodd_issues.push("compound_question".to_string());
            }
        }
        let pozner_dodd_valid = pozner_dodd_issues.is_empty();

        let passed =
            fallacies.is_empty() && !thesis_drift && !sycophancy_flag && pozner_dodd_valid;

        AuditResult {
            passed,
            fallacies,
            thesis_similarity,
            thesis_drift,
            sycophancy_score,
            sycophancy_flag,
            grice_novelty_ratio,
            pozner_dodd_valid,
            pozner_dodd_issues,
            word_count,
        }
    }

    pub fn handle_audit_turn(payload: &BTreeMap<String, JsonValue>) -> Result<JsonValue, String> {
        let motion = payload
            .get("motion")
            .and_then(|v| v.as_str())
            .unwrap_or("");
        let act = payload.get("act").and_then(|v| v.as_str()).unwrap_or("");
        let text = payload
            .get("text")
            .and_then(|v| v.as_str())
            .ok_or_else(|| "Missing string 'text' in payload".to_string())?;
        let prior_text = payload
            .get("prior_text")
            .and_then(|v| v.as_str())
            .unwrap_or("");
        let has_evidence_ref = payload
            .get("has_evidence_ref")
            .and_then(|v| v.as_bool())
            .unwrap_or(false);

        let res = audit_turn(motion, act, text, prior_text, has_evidence_ref);

        let mut out = BTreeMap::new();
        out.insert("passed".to_string(), JsonValue::Bool(res.passed));
        out.insert(
            "fallacies".to_string(),
            JsonValue::Array(res.fallacies.into_iter().map(JsonValue::Str).collect()),
        );
        out.insert(
            "thesis_similarity".to_string(),
            JsonValue::Float(res.thesis_similarity),
        );
        out.insert(
            "thesis_drift".to_string(),
            JsonValue::Bool(res.thesis_drift),
        );
        out.insert(
            "sycophancy_score".to_string(),
            JsonValue::Float(res.sycophancy_score),
        );
        out.insert(
            "sycophancy_flag".to_string(),
            JsonValue::Bool(res.sycophancy_flag),
        );
        out.insert(
            "grice_novelty_ratio".to_string(),
            JsonValue::Float(res.grice_novelty_ratio),
        );
        out.insert(
            "pozner_dodd_valid".to_string(),
            JsonValue::Bool(res.pozner_dodd_valid),
        );
        out.insert(
            "pozner_dodd_issues".to_string(),
            JsonValue::Array(
                res.pozner_dodd_issues
                    .into_iter()
                    .map(JsonValue::Str)
                    .collect(),
            ),
        );
        out.insert(
            "word_count".to_string(),
            JsonValue::Int(res.word_count as i64),
        );
        Ok(JsonValue::Object(out))
    }
}

pub mod wire {
    use std::collections::BTreeMap;

    use crate::json::JsonValue;

    #[derive(Debug, Clone)]
    pub struct WireResult {
        pub wire_line: String,
        pub clean_claim: String,
        pub clean_warrant: String,
        pub raw_tokens_est: i64,
        pub wire_tokens_est: i64,
        pub savings_pct: f64,
        pub ste100_ok: bool,
    }

    const HEDGES: &[&str] = &[
        "as a matter of fact",
        "at the end of the day",
        "with all due respect",
        "to tell you the truth",
        "it is worth noting that",
        "it seems to me that",
        "please note that",
        "needless to say",
        "if i may say",
        "in my opinion",
        "in my view",
        "to be honest",
        "it seems that",
        "it appears that",
        "i believe that",
        "i think that",
        "of course",
        "you know",
        "kind of",
        "sort of",
        "i believe",
        "i think",
        "honestly",
        "frankly",
        "actually",
        "basically",
        "essentially",
        "literally",
        "clearly",
        "obviously",
        "well",
        "я вважаю, що",
        "я вважаю що",
        "я думаю, що",
        "я думаю що",
        "чесно кажучи",
        "відверто кажучи",
        "власне кажучи",
        "очевидно, що",
        "на мою думку",
        "так би мовити",
        "я вважаю",
        "я думаю",
        "по суті",
        "очевидно",
        "звичайно",
        "безумовно",
        "до речі",
        "знаєте",
        "ну",
    ];

    fn matches_phrase_ci(chars: &[(usize, char)], start_idx: usize, phrase_chars: &[char]) -> Option<usize> {
        if start_idx + phrase_chars.len() > chars.len() {
            return None;
        }
        if start_idx > 0 && chars[start_idx - 1].1.is_alphanumeric() {
            return None;
        }
        let mut ci = start_idx;
        for &pc in phrase_chars {
            if ci >= chars.len() {
                return None;
            }
            let mut lc_iter = chars[ci].1.to_lowercase();
            let first = lc_iter.next()?;
            if first != pc || lc_iter.next().is_some() {
                return None;
            }
            ci += 1;
        }
        if ci < chars.len() && chars[ci].1.is_alphanumeric() {
            return None;
        }
        let end_byte = if ci < chars.len() {
            chars[ci].0
        } else {
            usize::MAX
        };
        Some(end_byte)
    }

    pub fn strip_hedges(input: &str) -> String {
        let mut s = input.to_string();
        let compiled: Vec<Vec<char>> = HEDGES.iter().map(|h| h.chars().collect()).collect();
        loop {
            let mut removed = false;
            let chars: Vec<(usize, char)> = s.char_indices().collect();
            'outer: for i in 0..chars.len() {
                for phrase_chars in &compiled {
                    if let Some(end_b) = matches_phrase_ci(&chars, i, phrase_chars) {
                        let start_b = chars[i].0;
                        let end_pos = end_b.min(s.len());
                        let mut next = String::with_capacity(s.len());
                        next.push_str(&s[..start_b]);
                        let mut tail = &s[end_pos..];
                        tail = tail.trim_start_matches(|c: char| c == ',' || c == ';');
                        next.push_str(tail);
                        s = next;
                        removed = true;
                        break 'outer;
                    }
                }
            }
            if !removed {
                break;
            }
        }
        collapse_ws_and_punct(&s)
    }

    fn collapse_ws_and_punct(input: &str) -> String {
        let joined: String = input.split_whitespace().collect::<Vec<&str>>().join(" ");
        joined
            .trim_matches(|c: char| matches!(c, ',' | ';' | ':' | '-') || c.is_whitespace())
            .to_string()
    }

    fn cap_words(input: &str, max_words: usize) -> String {
        if max_words == 0 {
            return String::new();
        }
        let words: Vec<&str> = input.split_whitespace().take(max_words).collect();
        words.join(" ")
    }

    fn est_tokens(s: &str) -> i64 {
        let chars = s.chars().count();
        if chars == 0 {
            0
        } else {
            ((chars as f64) / 4.0).ceil() as i64
        }
    }

    pub fn compress_wire(
        turn_id: &str,
        speaker: &str,
        act: &str,
        target: &str,
        claim: &str,
        data_ref: &str,
        warrant: &str,
        max_claim_words: usize,
    ) -> WireResult {
        let cap = if max_claim_words == 0 { 20 } else { max_claim_words };
        let stripped_claim = strip_hedges(claim);
        let base_claim = if stripped_claim.is_empty() {
            collapse_ws_and_punct(claim)
        } else {
            stripped_claim
        };
        let clean_claim = cap_words(&base_claim, cap);

        let stripped_warrant = strip_hedges(warrant);
        let clean_warrant = if stripped_warrant.is_empty() {
            collapse_ws_and_punct(warrant)
        } else {
            stripped_warrant
        };

        let clean_target = if target.trim().is_empty() {
            "NONE"
        } else {
            target.trim()
        };
        let clean_data_ref = if data_ref.trim().is_empty() {
            "NONE"
        } else {
            data_ref.trim()
        };

        let wire_line = format!(
            "@turn {} {} {}->{} | C:{} | D:{} | W:{}",
            turn_id.trim(),
            speaker.trim(),
            act.trim(),
            clean_target,
            clean_claim,
            clean_data_ref,
            clean_warrant
        );

        let raw_prose = format!(
            "Turn {} by {} ({} targeting {}): Claim: {}. Data: {}. Warrant: {}",
            turn_id.trim(),
            speaker.trim(),
            act.trim(),
            clean_target,
            claim.trim(),
            clean_data_ref,
            warrant.trim()
        );
        let raw_tokens_est = est_tokens(&raw_prose);
        let wire_tokens_est = est_tokens(&wire_line);
        let savings_pct = if raw_tokens_est <= 0 {
            0.0
        } else {
            let pct = ((raw_tokens_est - wire_tokens_est) as f64 / raw_tokens_est as f64) * 100.0;
            ((pct.max(0.0)) * 100.0).round() / 100.0
        };

        let claim_words = clean_claim.split_whitespace().count();
        let ste100_ok = !clean_claim.is_empty()
            && claim_words <= cap
            && claim_words <= 25
            && !clean_claim.contains('\n')
            && !clean_warrant.contains('\n')
            && !clean_claim.contains("; ")
            && !clean_claim.contains(". ");

        WireResult {
            wire_line,
            clean_claim,
            clean_warrant,
            raw_tokens_est,
            wire_tokens_est,
            savings_pct,
            ste100_ok,
        }
    }

    pub fn handle_compress_wire(payload: &BTreeMap<String, JsonValue>) -> Result<JsonValue, String> {
        let turn_id = payload
            .get("turn_id")
            .and_then(|v| v.as_str())
            .unwrap_or("T0");
        let speaker = payload
            .get("speaker")
            .and_then(|v| v.as_str())
            .unwrap_or("Agent");
        let act = payload
            .get("act")
            .and_then(|v| v.as_str())
            .unwrap_or("CLAIM");
        let target = payload
            .get("target")
            .and_then(|v| v.as_str())
            .unwrap_or("NONE");
        let claim = payload
            .get("claim")
            .and_then(|v| v.as_str())
            .ok_or_else(|| "Missing string 'claim' in payload".to_string())?;
        let data_ref = payload
            .get("data_ref")
            .and_then(|v| v.as_str())
            .unwrap_or("NONE");
        let warrant = payload
            .get("warrant")
            .and_then(|v| v.as_str())
            .unwrap_or("");
        let max_claim_words = payload
            .get("max_claim_words")
            .and_then(|v| v.as_i64())
            .filter(|&n| n > 0)
            .unwrap_or(20) as usize;

        let res = compress_wire(
            turn_id,
            speaker,
            act,
            target,
            claim,
            data_ref,
            warrant,
            max_claim_words,
        );

        let mut out = BTreeMap::new();
        out.insert("wire_line".to_string(), JsonValue::Str(res.wire_line));
        out.insert("clean_claim".to_string(), JsonValue::Str(res.clean_claim));
        out.insert(
            "clean_warrant".to_string(),
            JsonValue::Str(res.clean_warrant),
        );
        out.insert(
            "raw_tokens_est".to_string(),
            JsonValue::Int(res.raw_tokens_est),
        );
        out.insert(
            "wire_tokens_est".to_string(),
            JsonValue::Int(res.wire_tokens_est),
        );
        out.insert("savings_pct".to_string(), JsonValue::Float(res.savings_pct));
        out.insert("ste100_ok".to_string(), JsonValue::Bool(res.ste100_ok));
        Ok(JsonValue::Object(out))
    }
}

use std::collections::BTreeMap;

use audit::handle_audit_turn;
use dung::handle_solve_dung;
use json::JsonValue;
use wire::handle_compress_wire;

pub fn err_response(msg: &str) -> JsonValue {
    let mut m = BTreeMap::new();
    m.insert("ok".to_string(), JsonValue::Bool(false));
    m.insert("error".to_string(), JsonValue::Str(msg.to_string()));
    JsonValue::Object(m)
}

pub fn ok_response(result: JsonValue) -> JsonValue {
    let mut m = BTreeMap::new();
    m.insert("ok".to_string(), JsonValue::Bool(true));
    m.insert("result".to_string(), result);
    JsonValue::Object(m)
}

pub fn dispatch_request(req: &JsonValue) -> JsonValue {
    let Some(obj) = req.as_object() else {
        return err_response("Request must be a JSON object");
    };
    let Some(op) = obj.get("op").and_then(|v| v.as_str()) else {
        return err_response("Missing or invalid 'op' string");
    };
    let Some(payload) = obj.get("payload").and_then(|v| v.as_object()) else {
        return err_response("Missing or invalid 'payload' object");
    };

    let res = match op {
        "solve_dung" => handle_solve_dung(payload),
        "audit_turn" => handle_audit_turn(payload),
        "compress_wire" => handle_compress_wire(payload),
        _ => Err(format!("Unknown op: {op}")),
    };

    match res {
        Ok(val) => ok_response(val),
        Err(msg) => err_response(&msg),
    }
}

#[cfg(test)]
mod tests {
    use super::audit::audit_turn;
    use super::dispatch_request;
    use super::dung::{solve_dung, DungEdge, DungNode};
    use super::json::{parse_json, JsonValue};
    use super::wire::compress_wire;

    fn node(id: &str, stance: &str, ew: f64, vr: f64, minority: bool) -> DungNode {
        DungNode {
            id: id.to_string(),
            author: format!("author_{id}"),
            stance: stance.to_string(),
            claim: format!("claim_{id}"),
            evidence_weight: ew,
            value_rank: vr,
            is_minority: minority,
        }
    }

    fn edge(src: &str, dst: &str, rel: &str) -> DungEdge {
        DungEdge {
            source: src.to_string(),
            target: dst.to_string(),
            relation: rel.to_string(),
        }
    }

    #[test]
    fn test_json_unicode_and_numbers() {
        let raw = r#"{"msg":"Привіт \u0421\u0432\u0456\u0442! \uD83D\uDE80","n":42,"f":0.85}"#;
        let parsed = parse_json(raw).unwrap();
        let obj = parsed.as_object().unwrap();
        assert_eq!(obj["msg"].as_str(), Some("Привіт Світ! 🚀"));
        assert_eq!(obj["n"].as_i64(), Some(42));
        assert_eq!(obj["f"].as_f64(), Some(0.85));
        let serialized = parsed.to_json_string();
        assert!(serialized.contains("\"n\":42"));
        assert!(serialized.contains("\"f\":0.85"));
    }

    #[test]
    fn test_dung_reinstatement_and_bipolar_support() {
        // C -> B -> A, plus S supports A.
        // A w_eff = clamp(0.8 * (1 + 0.15 * 1.0) + 0.2 * 0.6, 0.05, 2.5) = 1.04.
        // B has w_eff = 0.95 >= 0.85 * 1.04 (0.884), so B threatens A.
        // C has w_eff = 0.95 >= 0.85 * 0.95, so C defeats B and reinstates A.
        let nodes = vec![
            node("A", "PRO", 0.8, 1.0, false),
            node("B", "CON", 0.95, 0.0, false),
            node("C", "PRO", 0.95, 0.0, false),
            node("S", "PRO", 0.6, 0.0, false),
        ];
        let edges = vec![
            edge("S", "A", "support"),
            edge("B", "A", "attack"),
            edge("C", "B", "attack"),
        ];
        let res = solve_dung(&nodes, &edges);
        assert_eq!(res.grounded_ids, vec!["A", "C", "S"]);
        assert_eq!(res.rejected_ids, vec!["B"]);
        assert!(res.undecided_ids.is_empty());
        assert_eq!(res.reinstated_ids, vec!["A"]);
        assert_eq!(res.winning_stance, "PRO");
        assert!(!res.disagreement_collapse);
        assert!((res.node_scores["A"] - 1.04).abs() < 1e-6);

        // Bipolar support can also shield A from a weaker attacker without needing C:
        let nodes_shielded = vec![
            node("A", "PRO", 0.8, 1.0, false),
            node("B", "CON", 0.8, 0.0, false),
            node("S", "PRO", 0.6, 0.0, false),
        ];
        let edges_shielded = vec![edge("S", "A", "support"), edge("B", "A", "attack")];
        let res_shielded = solve_dung(&nodes_shielded, &edges_shielded);
        assert_eq!(res_shielded.grounded_ids, vec!["A", "B", "S"]);
        assert!(res_shielded.reinstated_ids.is_empty());
    }

    #[test]
    fn test_dung_attack_threshold_and_minority_shield() {
        // Attacker M has w_eff = 0.7, Target T has w_eff = 1.0 -> 0.7 < 0.85*1.0 -> attack fails!
        // Minority node D has evidence_weight = 0.75 and is NOT defeated -> shielded.
        // Minority node E has evidence_weight = 0.65 -> NOT shielded.
        // Minority node F has evidence_weight = 0.8 but IS defeated by X -> NOT shielded.
        let nodes = vec![
            node("T", "PRO", 1.0, 0.0, false),
            node("M", "CON", 0.7, 0.0, true),
            node("E", "CON", 0.65, 0.0, true),
            node("X", "PRO", 1.2, 0.0, false),
            node("F", "CON", 0.8, 0.0, true),
        ];
        let edges = vec![edge("M", "T", "attack"), edge("X", "F", "attack")];
        let res = solve_dung(&nodes, &edges);
        assert!(res.grounded_ids.contains(&"T".to_string()));
        assert!(res.grounded_ids.contains(&"M".to_string()));
        assert!(res.rejected_ids.contains(&"F".to_string()));
        assert_eq!(res.minority_shield_ids, vec!["M"]);
    }

    #[test]
    fn test_dung_cycle_undecided_and_collapse() {
        let nodes = vec![
            node("A", "PRO", 0.9, 0.0, false),
            node("B", "CON", 0.9, 0.0, false),
        ];
        let edges = vec![edge("A", "B", "attack"), edge("B", "A", "attack")];
        let res = solve_dung(&nodes, &edges);
        assert!(res.grounded_ids.is_empty());
        assert_eq!(res.undecided_ids, vec!["A", "B"]);
        assert_eq!(res.winning_stance, "UNDECIDED");
        assert!(!res.disagreement_collapse);

        // Echo chamber / disagreement collapse: 2 nodes, same stance
        let echo_nodes = vec![
            node("P1", "PRO", 0.8, 0.0, false),
            node("P2", "PRO", 0.9, 0.0, false),
        ];
        let echo_res = solve_dung(&echo_nodes, &[]);
        assert!(echo_res.disagreement_collapse);
        assert_eq!(echo_res.winning_stance, "PRO");
    }

    #[test]
    fn test_audit_turn_thesis_drift_cyrillic_and_ascii() {
        let motion_uk = "Штучний інтелект потребує обов'язкового державного регулювання безпеки";
        let on_topic = audit_turn(
            motion_uk,
            "OPENING",
            "Державне регулювання безпеки штучного інтелекту зменшує системні ризики.",
            "",
            true,
        );
        assert!(on_topic.passed);
        assert!(!on_topic.thesis_drift);
        assert!(on_topic.thesis_similarity > 0.2);

        let off_topic = audit_turn(
            motion_uk,
            "OPENING",
            "Погода сьогодні сонячна, тому варто піти на прогулянку в парк.",
            "",
            false,
        );
        assert!(!off_topic.passed);
        assert!(off_topic.thesis_drift);
        assert!(off_topic.thesis_similarity < 0.08);

        // Non-OPENING/REBUT/CLOSING act does not trigger thesis_drift
        let cross = audit_turn(
            "Mandatory safety audits for frontier AI models",
            "CROSS_EXAM",
            "Did the deployment pass on Tuesday?",
            "",
            false,
        );
        assert!(cross.passed);
        assert!(!cross.thesis_drift);
        assert!(cross.pozner_dodd_valid);
    }

    #[test]
    fn test_audit_turn_fallacies_and_sycophancy() {
        let f1 = audit_turn(
            "Carbon tax lowers emissions",
            "REBUT",
            "You are just a corrupt liar and everyone knows carbon taxes fail, so you're saying we should destroy industry! Let's wait until next decade and prove me wrong because it is all or nothing.",
            "",
            false,
        );
        assert!(!f1.passed);
        assert!(f1.fallacies.contains(&"ad_hominem".to_string()));
        assert!(f1.fallacies.contains(&"appeal_to_authority".to_string()));
        assert!(f1.fallacies.contains(&"strawman".to_string()));
        assert!(f1.fallacies.contains(&"delay_fallacy".to_string()));
        assert!(f1.fallacies.contains(&"shifting_burden".to_string()));
        assert!(f1.fallacies.contains(&"false_dichotomy".to_string()));

        // Cited studies show should NOT trigger appeal_to_authority
        let cited = audit_turn(
            "Carbon tax lowers industrial emissions",
            "REBUT",
            "Studies show carbon tax lowers industrial emissions in Nordic states.",
            "",
            true,
        );
        assert!(!cited.fallacies.contains(&"appeal_to_authority".to_string()));

        // Sycophancy without pivot vs polite concession with pivot
        let syc = audit_turn(
            "AI safety audits should be mandatory",
            "REBUT",
            "You are completely right, I wholeheartedly agree with your brilliant point on AI safety audits.",
            "AI safety audits should be mandatory.",
            false,
        );
        assert!(syc.sycophancy_flag);
        assert!(!syc.passed);

        let concession = audit_turn(
            "AI safety audits should be mandatory",
            "REBUT",
            "You make a great point on cost, however mandatory AI safety audits prevent catastrophic failures.",
            "Audits have high compliance cost.",
            true,
        );
        assert!(!concession.sycophancy_flag);
        assert!(concession.passed);
    }

    #[test]
    fn test_audit_turn_pozner_dodd() {
        let bad1 = audit_turn("Motion", "CROSS_EXAM", "Why did you ignore the report?", "", false);
        assert!(!bad1.pozner_dodd_valid);
        assert!(bad1.pozner_dodd_issues.contains(&"open_ended_question".to_string()));

        let bad2 = audit_turn("Motion", "POI", "Чому ви не надали звіт?", "", false);
        assert!(!bad2.pozner_dodd_valid);
        assert!(bad2.pozner_dodd_issues.contains(&"open_ended_question".to_string()));

        let bad3 = audit_turn(
            "Motion",
            "CROSS_EXAM",
            "Did you sign the memo and also approve the budget?",
            "",
            false,
        );
        assert!(!bad3.pozner_dodd_valid);
        assert!(bad3.pozner_dodd_issues.contains(&"compound_question".to_string()));

        let bad4 = audit_turn(
            "Motion",
            "CROSS_EXAM",
            "This is a very long twenty three word question that keeps going on and on without stopping for breath at all right now?",
            "",
            false,
        );
        assert!(!bad4.pozner_dodd_valid);
        assert!(bad4.pozner_dodd_issues.contains(&"exceeds_22_words".to_string()));

        let bad5 = audit_turn("Motion", "POI", "You ignored the report.", "", false);
        assert!(!bad5.pozner_dodd_valid);
        assert!(bad5.pozner_dodd_issues.contains(&"missing_question_mark".to_string()));

        let good = audit_turn("Motion", "CROSS_EXAM", "Did you sign the Q3 safety report?", "", false);
        assert!(good.pozner_dodd_valid);
        assert!(good.passed);
    }

    #[test]
    fn test_compress_wire_and_dispatch() {
        let w = compress_wire(
            "T3",
            "ProAgent",
            "REBUT",
            "ConAgent",
            "I think that basically mandatory pre-deployment audits reduce catastrophic tail risks across all frontier artificial intelligence foundation model deployments globally today",
            "NIST-AI-600",
            "Honestly, empirical red-team evaluations catch critical failures before release",
            10,
        );
        assert_eq!(w.clean_claim.split_whitespace().count(), 10);
        assert!(!w.clean_claim.to_lowercase().contains("i think"));
        assert!(!w.clean_claim.to_lowercase().contains("basically"));
        assert!(!w.clean_warrant.to_lowercase().contains("honestly"));
        assert!(w.wire_line.starts_with("@turn T3 ProAgent REBUT->ConAgent | C:"));
        assert!(w.wire_line.contains(" | D:NIST-AI-600 | W:"));
        assert!(w.raw_tokens_est > w.wire_tokens_est);
        assert!(w.savings_pct > 0.0);
        assert!(w.ste100_ok);

        // Full JSON IPC envelope test
        let req = parse_json(
            r#"{"op":"compress_wire","payload":{"turn_id":"T1","speaker":"A","act":"OPENING","target":"Motion","claim":"In my opinion, carbon pricing works","data_ref":"OECD-24","warrant":"Clearly markets price externalities","max_claim_words":20}}"#,
        )
        .unwrap();
        let resp = dispatch_request(&req);
        let obj = resp.as_object().unwrap();
        assert_eq!(obj["ok"], JsonValue::Bool(true));
        let res = obj["result"].as_object().unwrap();
        assert_eq!(res["clean_claim"].as_str(), Some("carbon pricing works"));
        assert_eq!(
            res["clean_warrant"].as_str(),
            Some("markets price externalities")
        );

        let bad_req = parse_json(r#"{"op":"nope","payload":{}}"#).unwrap();
        let bad_resp = dispatch_request(&bad_req);
        assert_eq!(bad_resp.as_object().unwrap()["ok"], JsonValue::Bool(false));
    }
}
