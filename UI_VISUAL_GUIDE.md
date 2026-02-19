# TFGBV Detection System - Streamlit UI Screenshots & Visual Guide

## 🎨 Application Interface Overview

### Main Dashboard

The Streamlit app features a clean, modern interface with:

- **Sidebar**: System information, dataset statistics, and label categories
- **Main Content Area**: Tabbed interface with 4 main sections
- **Color-Coded Categories**: Each TFGBV category has a unique color
- **Interactive Charts**: Powered by Plotly for dynamic visualizations

---

## 🎯 Interface Components

### 1. Header Section

```
🛡️ TFGBV Detection System
Technology-Facilitated Gender-Based Violence Detection using NLP
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✅ Model loaded successfully!
```

### 2. Sidebar (Left Panel)

**System Information**

- Total Training Samples: 182,440
- Avg. Text Length: ~XXX chars
- Model Accuracy: 92.52%

**Label Distribution**

- Safe: 146,188 (80.13%)
- Harassment: 35,638 (19.53%)
- Threat: 467 (0.26%)
- Sexual Abuse: 147 (0.08%)

**Label Categories Quick Reference**

- 0 - Safe ✅: Non-harmful, clean content
- 1 - Harassment ⚠️: Toxic, offensive language
- 2 - Threat 🚨: Direct threats of violence
- 3 - Sexual Abuse 🛑: Sexual coercion/exploitation

**About Section**

- Model type and features
- Accuracy information
- Brief description

---

## 📑 Tab Navigation

### Tab 1: 🔍 Single Prediction

**Layout:**

```
┌─────────────────────────────────────────┐
│  Enter text to analyze:                 │
│  ┌───────────────────────────────────┐  │
│  │                                   │  │
│  │  Type or paste your text here...  │  │
│  │                                   │  │
│  └───────────────────────────────────┘  │
│                                         │
│  [🔍 Analyze Text]  [🗑️ Clear]         │
└─────────────────────────────────────────┘
```

**Results Display:**

- **Prediction Card**: Gradient purple background with large category icon
- **Confidence Score**: Displayed as percentage
- **Text Details**: Original and cleaned text length, predicted label
- **Probability Breakdown**: Progress bars for each category
- **Interactive Chart**: Bar chart showing all category probabilities
- **Interpretation**: Color-coded message based on category

**Visual Elements:**

- Category-specific colors:
  - Safe: Green (#28a745)
  - Harassment: Orange (#fd7e14)
  - Threat: Red (#dc3545)
  - Sexual Abuse: Purple (#6f42c1)

---

### Tab 2: 📝 Batch Prediction

**Upload CSV Option:**

```
┌──────────────────────────────────────────┐
│  📄 Upload a CSV file with a 'text'     │
│     column containing texts to analyze   │
│                                          │
│  [Choose a CSV file] 📁                  │
│                                          │
│  ► Preview Data (first 10 rows)         │
│                                          │
│  [🔍 Analyze All Texts]                  │
└──────────────────────────────────────────┘
```

**Manual Entry Option:**

```
┌──────────────────────────────────────────┐
│  📝 Enter multiple texts, one per line   │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │ Text 1                             │  │
│  │ Text 2                             │  │
│  │ Text 3                             │  │
│  │ ...                                │  │
│  └────────────────────────────────────┘  │
│                                          │
│  [🔍 Analyze All Texts]                  │
└──────────────────────────────────────────┘
```

**Results Display:**

- **Progress Bar**: During analysis
- **Summary Metrics**: Count cards for each category
- **Results Table**: Scrollable table with text, category, confidence
- **Download Button**: Export results as timestamped CSV

---

### Tab 3: 📊 Analytics

**Dataset Overview**

```
┌──────────┬──────────────┬───────────┐
│  Total   │  Avg. Text   │   Model   │
│ Samples  │    Length    │  Accuracy │
├──────────┼──────────────┼───────────┤
│ 182,440  │  XXX chars   │  92.52%   │
└──────────┴──────────────┴───────────┘
```

**Label Distribution Chart**

- Interactive donut chart (Plotly)
- Shows percentage and count for each category
- Color-coded by category
- Hover for details

**Detailed Class Breakdown**

```
┌───────┬──────────────┬─────────┬────────────┐
│ Label │  Category    │  Count  │ Percentage │
├───────┼──────────────┼─────────┼────────────┤
│   0   │ Safe         │ 146,188 │   80.13%   │
│   1   │ Harassment   │  35,638 │   19.53%   │
│   2   │ Threat       │     467 │    0.26%   │
│   3   │ Sexual Abuse │     147 │    0.08%   │
└───────┴──────────────┴─────────┴────────────┘
```

**Model Performance Metrics**

```
┌──────────────┬───────────┬────────┬──────────┬─────────┐
│  Category    │ Precision │ Recall │ F1-Score │ Support │
├──────────────┼───────────┼────────┼──────────┼─────────┤
│ Safe         │   0.97    │  0.95  │   0.96   │ 29,238  │
│ Harassment   │   0.81    │  0.84  │   0.83   │  7,128  │
│ Threat       │   0.16    │  0.66  │   0.26   │    93   │
│ Sexual Abuse │   0.07    │  0.48  │   0.13   │    29   │
└──────────────┴───────────┴────────┴──────────┴─────────┘
```

---

### Tab 4: ℹ️ Help

**Sections:**

1. **Getting Started**: Quick guide for new users
2. **Understanding Categories**: Detailed category descriptions
3. **Tips for Best Results**: Best practices
4. **Technical Details**: Model information
5. **Important Notes**: Ethical considerations
6. **Support**: Resources and documentation links

---

## 🎨 Color Scheme

### Primary Colors

- **Primary**: Purple gradient (#667eea to #764ba2)
- **Background**: White (#ffffff)
- **Text**: Dark gray (#262730)

### Category Colors

- **Safe**: Green (#28a745) ✅
- **Harassment**: Orange (#fd7e14) ⚠️
- **Threat**: Red (#dc3545) 🚨
- **Sexual Abuse**: Purple (#6f42c1) 🛑

### UI Elements

- **Success**: Green alerts
- **Warning**: Yellow/orange alerts
- **Error**: Red alerts
- **Info**: Blue alerts

---

## 🖱️ Interactive Features

### Single Prediction Tab

- Text input with placeholder
- Real-time character count
- Analyze button (primary CTA)
- Clear button for quick reset
- Expandable sections (cleaned text, interpretation)
- Interactive Plotly chart (zoom, pan, hover)

### Batch Prediction Tab

- File uploader with drag-and-drop
- Radio button selection for input method
- Progress bar during analysis
- Expandable preview
- Download results button
- Responsive table

### Analytics Tab

- Interactive donut chart
- Hover tooltips
- Responsive data tables
- Expandable sections

### Help Tab

- Collapsible sections
- Code examples
- Copy-to-clipboard for code
- External resource links

---

## 📱 Responsive Design

The app is optimized for:

- **Desktop**: Full width, multi-column layout
- **Tablet**: Adjusted column widths
- **Mobile**: Single column, stacked elements (Streamlit handles this automatically)

---

## 🎯 User Flow Examples

### Example 1: Quick Single Text Check

1. Open app → lands on Single Prediction tab
2. Enter text in text area
3. Click "Analyze Text"
4. View result card with category and confidence
5. Scroll down for detailed breakdown and chart

### Example 2: Batch CSV Analysis

1. Click "Batch Prediction" tab
2. Select "Upload CSV File"
3. Drag and drop CSV file
4. Click "Preview Data" to verify
5. Click "Analyze All Texts"
6. Wait for progress bar
7. View summary metrics and results table
8. Click "Download Results as CSV"

### Example 3: View Model Stats

1. Click "Analytics" tab
2. View dataset overview metrics
3. Explore interactive label distribution chart
4. Review detailed class breakdown table
5. Check model performance metrics

---

## 💡 UI Best Practices Implemented

### User Experience

✅ Clear, consistent navigation with tabs
✅ Visual feedback (progress bars, success/error messages)
✅ Preview before action (CSV preview, cleaned text)
✅ Downloadable results for batch operations
✅ Help documentation built-in
✅ Color-coded categories for quick recognition

### Performance

✅ Caching for model and data (@st.cache_resource)
✅ Efficient batch processing with progress updates
✅ Lazy loading of visualizations
✅ Minimal re-renders

### Accessibility

✅ High contrast colors
✅ Clear labels and descriptions
✅ Descriptive button text
✅ Help tooltips
✅ Logical tab order

---

## 🚀 Quick Tips for Users

1. **First Time?** Start with the "Help" tab to understand categories
2. **Testing?** Try the example texts in Single Prediction
3. **Large Dataset?** Use CSV upload in Batch Prediction
4. **Need Context?** Check the Analytics tab for model insights
5. **Stuck?** Every tab has helpful tooltips and instructions

---

## 🎉 Feature Highlights

### What Makes This UI Special

- **All-in-One**: No need to switch between command line and files
- **Visual**: See probability distributions, not just numbers
- **Batch-Friendly**: Process hundreds of texts in seconds
- **Export-Ready**: Download results with timestamps
- **Informative**: Built-in help and model transparency
- **Beautiful**: Modern, professional gradient design
- **Fast**: Cached model loads instantly

---

For developers interested in customization, see the inline comments in `streamlit_app.py` for detailed implementation notes.
