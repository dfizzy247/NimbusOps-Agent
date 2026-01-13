# NimbusOps Visual Assets

> **Note**: This is a supporting documentation file for the images folder. The main project README is at the repository root: `../../README.md`

This folder contains all screenshots and visual documentation for the NimbusOps project.

## 📁 Folder Structure

```
images/
├── architecture/     # System architecture and graph visualizations
├── ui/              # User interface screenshots
├── monitoring/      # Observability and tracing dashboards
└── code/            # Code snippets and examples
```

## 🖼️ Image Inventory

### Architecture (`architecture/`)

#### `langgraph-studio-graph.png`
**Description**: Complete LangGraph agent workflow visualization

**Shows**:
- Entry point: start → load_memory → triage_message
- 4 interrupt nodes: notify_interrupt, draft_response, schedule_interrupt, clarify_interrupt
- HITL checkpoint: handle_feedback (where human approval happens)
- Memory persistence: update_memory → done
- Conditional routing with colored edges

**Usage**: Main architecture diagram for README and documentation

**Dimensions**: 1024x520px

---

### User Interface (`ui/`)

#### `input-form.png`
**Description**: LangGraph Studio input configuration panel

**Shows**:
- All required state fields (Messages, Triage Decision, etc.)
- Field types and requirements
- YAML/RAW toggle options
- Submit button

**Usage**: Tutorial for testing the agent in LangGraph Studio

**Dimensions**: 1024x768px

#### `test-example.png`
**Description**: Live test configuration with urgent incident

**Shows**:
- Sample message: "URGENT: Production database is down!"
- Memory namespace: user:demo
- Triage decision dropdown
- User preferences configuration

**Usage**: Example of how to configure a test run

**Dimensions**: 1024x768px

---

### Monitoring (`monitoring/`)

#### `langsmith-tracing.png`
**Description**: LangSmith observability dashboard

**Shows**:
- Run history with 24+ test executions
- Performance metrics (tokens, latency, cost)
- Error tracking and debugging
- Input/output logging
- Filter and search capabilities

**Key Metrics Visible**:
- Run Count: 24
- Total Tokens: 10,884
- Cost: $0.00 (HuggingFace free tier)
- Median Tokens: 287
- Error Rate: 41% (dev/testing)
- P50 Latency: 0.109s

**Usage**: Demonstrate production monitoring and cost tracking

**Dimensions**: 1024x768px

---

### Code Examples (`code/`)

*Code screenshots to be added - showing key implementation details without sensitive information*

**Planned screenshots**:
- `graph-definition.png` - StateGraph creation and node definitions
- `triage-node.png` - LLM-powered message classification
- `dual-provider-config.png` - OpenAI/HuggingFace configuration
- `interrupt-example.png` - HITL interrupt implementation

---

## 🎨 Image Guidelines

### Quality Standards
- **Resolution**: Minimum 1024px width for screenshots
- **Format**: PNG for UI/screenshots, SVG for diagrams
- **Compression**: Optimized but readable text
- **Background**: Dark theme for consistency

### Security Requirements
✅ **Safe to Include**:
- Graph visualizations
- UI layouts and forms
- Example messages (generic)
- Performance metrics
- Code structure and logic

❌ **Never Include**:
- API keys or tokens
- Real email addresses
- Internal URLs/IPs
- Personal information
- Database credentials
- Organization-specific data

### Naming Convention
- Use kebab-case: `langgraph-studio-graph.png`
- Descriptive names: `test-example.png` not `screenshot1.png`
- No spaces or special characters
- Include context in name

---

## 📝 Usage in Documentation

### In README.md
```markdown
![NimbusOps Architecture](docs/images/architecture/langgraph-studio-graph.png)
```

### In ARCHITECTURE.md
```markdown
## Graph Visualization
![Agent Graph](../images/architecture/langgraph-studio-graph.png)
```

### In QUICKSTART.md
```markdown
### Testing Example
![Test Configuration](../images/ui/test-example.png)
```

---

## 🔄 Updating Images

When updating screenshots:

1. **Maintain consistency**: Use same theme, resolution, zoom level
2. **Update documentation**: If image content changes significantly
3. **Version control**: Git tracks changes automatically
4. **Optimize size**: Use PNG compression tools if needed
5. **Test links**: Ensure all documentation links still work

---

## 📊 Image Optimization (Optional)

```bash
# Using optipng
optipng -o7 *.png

# Using ImageMagick
mogrify -strip -quality 85 *.png

# Check file sizes
ls -lh *.png
```

---

## 🎥 Video Assets

Demo videos should be:
- Uploaded to YouTube or similar platform
- Linked in README, not embedded in repo
- Kept under 5 minutes for engagement
- Include captions for accessibility

**Video thumbnail**: Should be stored here as `video-thumbnail.png`

---

## ✅ Pre-Commit Checklist

Before committing new images:

- [ ] No sensitive information visible
- [ ] Image is clear and readable
- [ ] Proper naming convention used
- [ ] Placed in correct subfolder
- [ ] Documentation updated to reference image
- [ ] File size is reasonable (<2MB per image)
- [ ] Alt text added in markdown

---

*Last Updated: January 2026*
*Total Images: 4 (+ code screenshots pending)*
