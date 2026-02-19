# TFGBV Detection System - Streamlit UI Guide

## 🚀 Quick Start - Running the Streamlit App

### Installation

1. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

2. **Make sure you have trained the model first:**
   ```bash
   python tfgbv_detection_pipeline.py
   ```
   This generates `model.pkl` and `vectorizer.pkl` files needed by the app.

### Running the App

**Start the Streamlit application:**

```bash
streamlit run streamlit_app.py
```

The app will automatically open in your default web browser at `http://localhost:8501`

---

## 📱 Features Overview

### 1. 🔍 Single Prediction Tab

- Analyze individual texts for TFGBV content
- View prediction category and confidence score
- See probability breakdown for all categories
- Interactive visualizations
- Real-time analysis

**How to use:**

1. Go to the "Single Prediction" tab
2. Enter or paste your text in the text area
3. Click "Analyze Text"
4. View the results with detailed probability breakdown

### 2. 📝 Batch Prediction Tab

- Analyze multiple texts at once
- Two input methods:
  - **Upload CSV file**: Must contain a 'text' column
  - **Enter multiple texts**: One text per line
- Download results as CSV
- Summary statistics for batch analysis

**How to use CSV upload:**

1. Prepare a CSV file with a 'text' column
2. Upload the file
3. Preview the data
4. Click "Analyze All Texts"
5. Download results

**How to use manual entry:**

1. Enter multiple texts, one per line
2. Click "Analyze All Texts"
3. View results and download CSV

### 3. 📊 Analytics Tab

- View dataset statistics
- Model performance metrics
- Label distribution charts
- Interactive visualizations with Plotly
- Detailed class breakdown

### 4. ℹ️ Help Tab

- Complete documentation
- Category explanations
- Tips for best results
- Technical details
- Ethical considerations

---

## 🎨 UI Features

### Visual Design

- ✨ Gradient color schemes
- 📊 Interactive Plotly charts
- 🎯 Category-specific color coding:
  - **Safe**: Green (✅)
  - **Harassment**: Orange (⚠️)
  - **Threat**: Red (🚨)
  - **Sexual Abuse**: Purple (🛑)
- 📱 Responsive layout
- 🌟 Modern, professional interface

### Sidebar Information

- System information
- Dataset statistics
- Label category descriptions
- Model details
- Quick reference

---

## 💡 Usage Examples

### Example 1: Single Text Analysis

```
Input: "Have a great day!"
Output: Safe (63.4% confidence)
```

### Example 2: Batch Analysis

Create a CSV file with texts:

```csv
text
"Hello, how are you?"
"You're an idiot!"
"I will find you and hurt you"
```

Upload and get results for all texts at once.

---

## 📊 Understanding Results

### Confidence Scores

- **High (> 80%)**: Model is very confident in the prediction
- **Medium (60-80%)**: Moderate confidence
- **Low (< 60%)**: Low confidence, manual review recommended

### Probability Breakdown

Shows the probability for each category:

- Helps understand alternative classifications
- Useful for borderline cases
- Provides transparency in decision-making

---

## 🎯 Best Practices

1. **Review low-confidence predictions manually**
2. **Consider context** - the model may miss cultural nuances
3. **Use as a screening tool**, not definitive judgment
4. **Test with various text types** to understand model behavior
5. **Keep track of false positives/negatives** for future improvements

---

## 🔧 Customization

### Modify Colors

Edit the CSS in `streamlit_app.py` (lines 30-60):

```python
.safe-label { color: #28a745; }
.harassment-label { color: #fd7e14; }
```

### Change Port

Run Streamlit on a different port:

```bash
streamlit run streamlit_app.py --server.port 8502
```

### Adjust Theme

Create `.streamlit/config.toml`:

```toml
[theme]
primaryColor = "#667eea"
backgroundColor = "#ffffff"
secondaryBackgroundColor = "#f0f2f6"
textColor = "#262730"
font = "sans serif"
```

---

## 🐛 Troubleshooting

### Issue: "Model files not found"

**Solution:** Run `python tfgbv_detection_pipeline.py` to train the model first.

### Issue: "Module not found"

**Solution:** Install missing dependencies:

```bash
pip install streamlit plotly pandas numpy scikit-learn
```

### Issue: Port already in use

**Solution:** Use a different port:

```bash
streamlit run streamlit_app.py --server.port 8502
```

### Issue: Streamlit not opening in browser

**Solution:** Manually navigate to `http://localhost:8501` in your browser.

---

## 📱 Deployment Options

### Local Network Access

```bash
streamlit run streamlit_app.py --server.address 0.0.0.0
```

### Streamlit Cloud (Free)

1. Push your code to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Deploy your app
4. Share the URL

### Docker Deployment

Create a `Dockerfile`:

```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8501
CMD ["streamlit", "run", "streamlit_app.py"]
```

---

## 🔒 Security Considerations

- **Do not expose** the app publicly without authentication
- **Implement rate limiting** for production use
- **Sanitize inputs** to prevent injection attacks
- **Log predictions** for audit trails (if required)
- **Handle sensitive data** according to privacy regulations

---

## 📈 Performance Tips

1. **Caching**: Model and data are cached using `@st.cache_resource` and `@st.cache_data`
2. **Batch Processing**: Use batch prediction for multiple texts
3. **Memory**: For large datasets, process in chunks
4. **Response Time**: First load may be slow due to model loading

---

## 🎓 Advanced Features

### Session State

Track user interactions across reruns:

```python
if 'prediction_history' not in st.session_state:
    st.session_state.prediction_history = []
```

### Custom Components

Add custom visualizations or widgets as needed.

### API Integration

Convert predictions to API endpoints for external applications.

---

## 📞 Support & Resources

- **README.md**: Complete project documentation
- **quick_start.py**: Quick reference guide
- **tfgbv_detection_pipeline.py**: Training pipeline details
- **Streamlit Docs**: https://docs.streamlit.io

---

## 🌟 Future Enhancements

Potential features to add:

- User authentication
- Prediction history tracking
- Export reports (PDF)
- Real-time monitoring dashboard
- Multi-language support
- Model retraining interface
- A/B testing capabilities
- Feedback collection system

---

**Enjoy your TFGBV Detection System! 🛡️**

For questions or issues, refer to the main README.md or project documentation.
