// script.js

const API_BASE = 'http://127.0.0.1:8000'; // Adjust if backend is on different port

let currentDatasetId = null;
let currentAnalysisData = null;
let chartControlSummary = null;

// Utility functions
function getToken() {
    return localStorage.getItem('token');
}

function setToken(token) {
    localStorage.setItem('token', token);
}

function clearToken() {
    localStorage.removeItem('token');
}

function showError(elementId, message) {
    const el = document.getElementById(elementId);
    if (!el) {
        console.warn(`Message element not found: ${elementId}`);
        return;
    }
    let text = '';
    if (typeof message === 'string') {
        text = message;
    } else if (message && typeof message === 'object') {
        if (message.detail) {
            text = typeof message.detail === 'string' ? message.detail : JSON.stringify(message.detail);
        } else {
            text = JSON.stringify(message);
        }
    } else {
        text = String(message);
    }
    el.textContent = text;
    el.classList.remove('hidden', 'text-green-500', 'bg-emerald-50', 'border-emerald-200');
    el.classList.add('text-red-600');
    if (elementId === 'chartMessage') {
        el.classList.remove('border-emerald-200', 'bg-emerald-50', 'text-green-600');
        el.classList.add('border-red-200', 'bg-red-50');
    }
}

function hideError(elementId) {
    const el = document.getElementById(elementId);
    if (!el) {
        return;
    }
    el.classList.add('hidden');
}

function showSuccess(elementId, message) {
    const el = document.getElementById(elementId);
    if (!el) {
        console.warn(`Message element not found: ${elementId}`);
        return;
    }
    el.textContent = message;
    el.classList.remove('hidden', 'text-red-600', 'bg-red-50', 'border-red-200');
    el.classList.add('text-green-600');
    if (elementId === 'chartMessage') {
        el.classList.remove('border-red-200', 'bg-red-50', 'text-red-600');
        el.classList.add('border-emerald-200', 'bg-emerald-50');
    }
}

function setLoading(buttonId, loading) {
    const btn = document.getElementById(buttonId);
    const originalText = btn.dataset.originalText || btn.textContent;

    if (!btn.dataset.originalText) {
        btn.dataset.originalText = originalText;
    }

    if (loading) {
        btn.disabled = true;
        btn.innerHTML = '<span class="inline-block mr-2">⏳</span>Loading...';
        btn.classList.add('opacity-50', 'cursor-not-allowed');
    } else {
        btn.disabled = false;
        btn.innerHTML = btn.dataset.originalText;
        btn.classList.remove('opacity-50', 'cursor-not-allowed');
    }
}

function escapeHtml(value) {
    return String(value ?? '')
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#039;');
}

// Generate chart explanation based on chart type
function generateChartExplanation(chartType, xColumn, yColumn) {
    const explanations = {
        bar: `This bar chart displays the distribution of ${yColumn} across different categories of ${xColumn}. Each bar represents a distinct category, allowing for easy comparison of values.`,
        line: `This line chart shows trends in ${yColumn} over ${xColumn}. The connected points reveal patterns and changes across the data range.`,
        area: `This area chart emphasizes volume and trend changes in ${yColumn} across ${xColumn}.`,
        composed: `This composed chart combines bars and a trend line for ${yColumn} across ${xColumn}.`,
        pie: `This pie chart illustrates the proportion of each category in ${xColumn} relative to the total ${yColumn}. Each slice represents a portion of the whole.`,
        scatter: `This scatter plot shows the relationship between ${xColumn} and ${yColumn}. Points are scattered to visualize correlations and patterns in the data.`,
        histogram: `This histogram displays the frequency distribution of ${xColumn}. It shows how often values fall into specific ranges or bins.`,
        radar: `This radar chart compares aggregated ${yColumn} values across categories in ${xColumn}.`,
        radial: `This radial bar chart compares aggregated ${yColumn} values in a compact circular layout.`,
        treemap: `This treemap sizes each category by aggregated ${yColumn}, making large contributors easy to spot.`,
        heatmap: `This heatmap shows correlation strength between numeric columns.`
    };
    return explanations[chartType] || 'This chart visualizes the selected data.';
}

function getColumnType(columnName) {
    if (!chartControlSummary || !chartControlSummary.data_types) {
        return '';
    }
    return String(chartControlSummary.data_types[columnName] || '').toLowerCase();
}

function isNumericColumn(columnName) {
    const dtype = getColumnType(columnName);
    return dtype.includes('int') || dtype.includes('float') || dtype.includes('number') || dtype.includes('double') || dtype.includes('decimal');
}

function validateCustomChartSelection(chartType, xColumn, yColumn) {
    if (!currentDatasetId) {
        return 'Please upload a dataset before generating a chart.';
    }

    if (chartType === 'heatmap') {
        return null;
    }

    if (!xColumn || (chartType !== 'histogram' && !yColumn)) {
        return 'Please select all chart options.';
    }

    const xIsNumeric = isNumericColumn(xColumn);
    const yIsNumeric = isNumericColumn(yColumn);

    if (chartType === 'histogram') {
        if (!xIsNumeric) {
            return `Histogram needs a numeric column. Choose a numeric X column.`;
        }
        return null;
    }

    if (chartType === 'pie') {
        if (xColumn === yColumn) {
            return 'Pie chart needs two different columns: a category column and a numeric value column.';
        }
        if (xIsNumeric) {
            return `Pie chart cannot use '${xColumn}' as the category column. Choose a text or category column.`;
        }
        if (!yIsNumeric) {
            return `Pie chart cannot use '${yColumn}' as the value column. Choose a numeric column.`;
        }
    }

    if (['bar', 'line', 'area', 'composed', 'radar', 'radial', 'treemap'].includes(chartType)) {
        if (!yIsNumeric) {
            return `${chartType.charAt(0).toUpperCase() + chartType.slice(1)} chart needs a numeric value column.`;
        }
    }

    if (['bar', 'pie', 'radar', 'radial', 'treemap', 'composed'].includes(chartType)) {
        if (xColumn === yColumn) {
            return 'This chart works better with different category and value columns. Please choose another X or Y column.';
        }
    }

    if (chartType === 'scatter' && (!xIsNumeric || !yIsNumeric)) {
        return 'Scatter plots need numeric X and Y columns.';
    }

    return null;
}

// Login
if (document.getElementById('loginForm')) {
    document.getElementById('loginBtn').dataset.originalText = 'Login';
    document.getElementById('loginForm').addEventListener('submit', async (e) => {
        e.preventDefault();
        hideError('errorMessage');
        setLoading('loginBtn', true);
        const formData = new FormData(e.target);
        try {
            const response = await fetch(`${API_BASE}/api/v1/auth/login`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    email: formData.get('email'),
                    password: formData.get('password')
                })
            });
            const data = await response.json();
            if (response.ok) {
                setToken(data.access_token);
                window.location.href = 'dashboard.html';
            } else {
                showError('errorMessage', data.detail || 'Login failed');
            }
        } catch (error) {
            showError('errorMessage', 'Network error');
        } finally {
            setLoading('loginBtn', false);
        }
    });
}

// Register
if (document.getElementById('registerForm')) {
    document.getElementById('registerBtn').dataset.originalText = 'Register';
    document.getElementById('registerForm').addEventListener('submit', async (e) => {
        e.preventDefault();
        hideError('errorMessage');
        setLoading('registerBtn', true);
        const formData = new FormData(e.target);
        if (formData.get('password') !== formData.get('confirmPassword')) {
            showError('errorMessage', 'Passwords do not match');
            setLoading('registerBtn', false);
            return;
        }
        try {
            const response = await fetch(`${API_BASE}/api/v1/auth/register`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    name: formData.get('name'),
                    email: formData.get('email'),
                    password: formData.get('password')
                })
            });
            const data = await response.json();
            if (response.ok) {
                alert('Registration successful! Please login.');
                window.location.href = 'login.html';
            } else {
                showError('errorMessage', data.detail || 'Registration failed');
            }
        } catch (error) {
            showError('errorMessage', 'Network error');
        } finally {
            setLoading('registerBtn', false);
        }
    });
}

// Dashboard
if (window.location.pathname.includes('dashboard.html')) {
    const pageSections = Array.from(document.querySelectorAll('[data-page-section]'));
    const navButtons = Array.from(document.querySelectorAll('#sidebarNav [data-section-nav]'));
    const jumpButtons = Array.from(document.querySelectorAll('[data-section-jump]'));
    const sectionLabels = {
        'dashboard-section': 'Dashboard',
        'upload-section': 'Upload',
        'insights-section': 'Summary',
        'charts-section': 'Charts',
        'ai-query-section': 'AI Query'
    };

    function showDashboardSection(sectionId) {
        pageSections.forEach((section) => {
            section.classList.toggle('hidden', section.id !== sectionId);
        });

        navButtons.forEach((button) => {
            const isActive = button.dataset.sectionNav === sectionId;
            button.classList.toggle('bg-slate-900', isActive);
            button.classList.toggle('text-white', isActive);
            button.classList.toggle('text-slate-200', isActive);
            button.classList.toggle('text-slate-300', !isActive);
        });

        setText('activeSectionLabel', sectionLabels[sectionId] || 'Dashboard');
        window.scrollTo({ top: 0, behavior: 'smooth' });
    }

    navButtons.forEach((button) => {
        button.addEventListener('click', () => {
            showDashboardSection(button.dataset.sectionNav);
        });
    });

    jumpButtons.forEach((button) => {
        button.addEventListener('click', () => {
            showDashboardSection(button.dataset.sectionJump);
        });
    });

    function setText(elementId, value) {
        const element = document.getElementById(elementId);
        if (element) {
            element.textContent = value;
        }
    }

    function setOverviewBadge(text, tone = 'slate') {
        const badge = document.getElementById('overviewStatusBadge');
        if (!badge) {
            return;
        }
        const tones = {
            slate: 'border-slate-200 bg-slate-50 text-slate-700',
            cyan: 'border-cyan-200 bg-cyan-50 text-cyan-800',
            emerald: 'border-emerald-200 bg-emerald-50 text-emerald-800',
            amber: 'border-amber-200 bg-amber-50 text-amber-800'
        };
        badge.className = `rounded-full border px-4 py-2 text-sm font-semibold ${tones[tone] || tones.slate}`;
        badge.textContent = text;
    }

    function setStepState(elementId, text, tone = 'slate') {
        const element = document.getElementById(elementId);
        if (!element) {
            return;
        }
        const tones = {
            slate: 'mt-1 text-xs font-semibold text-slate-500',
            cyan: 'mt-1 text-xs font-semibold text-cyan-700',
            emerald: 'mt-1 text-xs font-semibold text-emerald-700',
            amber: 'mt-1 text-xs font-semibold text-amber-700',
            fuchsia: 'mt-1 text-xs font-semibold text-fuchsia-700'
        };
        element.className = tones[tone] || tones.slate;
        element.textContent = text;
    }

    function updateDashboardOverview(summary = null, uploadData = null) {
        if (!currentDatasetId) {
            setOverviewBadge('No dataset loaded', 'slate');
            return;
        }

        if (!summary) {
            const fileLabel = uploadData?.file_name || uploadData?.filename || `Dataset #${currentDatasetId}`;
            setText('headerDatasetChip', `Dataset #${currentDatasetId}`);
            setOverviewBadge('Dataset uploaded', 'cyan');
            setText('overviewDatasetStatus', 'Uploaded');
            setText('overviewDatasetDetail', fileLabel);
            setText('overviewRows', uploadData?.rows?.toLocaleString?.() || uploadData?.rows || '-');
            setText('overviewColumns', uploadData?.columns || '-');
            setText('overviewColumnMix', 'Analyze for type mix');
            setText('overviewQuality', 'Pending');
            setText('overviewQualityDetail', 'Run analysis');
            setText('overviewChartCount', '0 charts');
            setText('overviewFocus', 'Dataset uploaded. Run analysis to generate summaries, quality recommendations, and charts.');
            setText('overviewNumericPill', '0 numeric');
            setText('overviewCategoryPill', '0 category');
            setStepState('stepUpload', 'Complete', 'cyan');
            setStepState('stepSummary', 'Run analysis', 'amber');
            setStepState('stepCharts', 'Waiting', 'slate');
            setStepState('stepAi', 'After analysis', 'slate');
            return;
        }

        const numericCount = (summary.numeric_columns || []).length;
        const categoryCount = (summary.categorical_columns || []).length;
        const missingTotal = Number(summary.missing_values?.total_missing || 0);
        const duplicateTotal = Number(summary.duplicates?.total_duplicate_rows || 0);
        const chartCount = getRecommendedChartRequests(summary).length;
        const hasQualityIssues = missingTotal > 0 || duplicateTotal > 0;

        setText('headerDatasetChip', `Dataset #${currentDatasetId}`);
        setOverviewBadge('Analysis ready', hasQualityIssues ? 'amber' : 'emerald');
        setText('overviewDatasetStatus', 'Analyzed');
        setText('overviewDatasetDetail', `Dataset #${currentDatasetId}`);
        setText('overviewRows', Number(summary.total_rows || 0).toLocaleString());
        setText('overviewColumns', summary.total_columns || '0');
        setText('overviewColumnMix', `${numericCount} numeric, ${categoryCount} category`);
        setText('overviewQuality', hasQualityIssues ? 'Needs Review' : 'Clean');
        setText('overviewQualityDetail', hasQualityIssues ? `${missingTotal.toLocaleString()} missing, ${duplicateTotal.toLocaleString()} duplicate` : 'No major issues');
        setText('overviewChartCount', `${chartCount} recommended charts`);
        setText('overviewFocus', hasQualityIssues
            ? 'Review the improvement suggestions before trusting model outputs or final reports.'
            : 'The dataset is ready for chart exploration, reporting, and AI-assisted questions.');
        setText('overviewNumericPill', `${numericCount} numeric`);
        setText('overviewCategoryPill', `${categoryCount} category`);
        setStepState('stepUpload', 'Complete', 'cyan');
        setStepState('stepSummary', 'Ready', 'emerald');
        setStepState('stepCharts', chartCount ? 'Generated' : 'Limited', chartCount ? 'fuchsia' : 'amber');
        setStepState('stepAi', 'Ready', 'amber');
    }

    showDashboardSection('dashboard-section');
    if (!getToken()) {
        window.location.href = 'login.html';
    }


    // Logout
    document.getElementById('logoutBtn').addEventListener('click', () => {
        clearToken();
        window.location.href = 'login.html';
    });

    // Upload
    document.getElementById('uploadBtn').dataset.originalText = 'Upload';
    document.getElementById('uploadForm').addEventListener('submit', async (e) => {
        e.preventDefault();
        hideError('uploadMessage');
        setLoading('uploadBtn', true);

        const fileInput = document.getElementById('file');
        const file = fileInput.files[0];

        // Validate file selection
        if (!file) {
            showError('uploadMessage', '❌ Please select a file to upload.');
            setLoading('uploadBtn', false);
            return;
        }

        // Validate file type
        const allowedTypes = ['text/csv', 'application/vnd.ms-excel', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'];
        if (!allowedTypes.includes(file.type) && !file.name.toLowerCase().endsWith('.csv') && !file.name.toLowerCase().endsWith('.xlsx')) {
            showError('uploadMessage', '❌ Please select a valid CSV or Excel file.');
            setLoading('uploadBtn', false);
            return;
        }

        // Validate file size (max 10MB)
        const maxSize = 10 * 1024 * 1024; // 10MB
        if (file.size > maxSize) {
            showError('uploadMessage', '❌ File size must be less than 10MB.');
            setLoading('uploadBtn', false);
            return;
        }

        const formData = new FormData();
        formData.append('file', file);

        try {
            const response = await fetch(`${API_BASE}/api/v1/datasets/upload`, {
                method: 'POST',
                headers: { 'Authorization': `Bearer ${getToken()}` },
                body: formData
            });

            if (response.ok) {
                const data = await response.json();
                currentDatasetId = data.id;
                currentAnalysisData = null;
                updateDashboardOverview(null, data);
                showDashboardSection('upload-section');
                showSuccess('uploadMessage', '✅ Dataset uploaded successfully! You can now analyze it.');
            } else {
                const errorData = await response.json();
                showError('uploadMessage', `❌ Upload failed: ${errorData.detail || 'Unknown error'}`);
            }
        } catch (error) {
            showError('uploadMessage', '❌ Network error during upload. Please try again.');
        } finally {
            setLoading('uploadBtn', false);
        }
    });

    // Analyze
    document.getElementById('analyzeBtn').addEventListener('click', async () => {
        if (!currentDatasetId) {
            showError('uploadMessage', '❌ Please upload a dataset first before analyzing.');
            return;
        }

        if (!getToken()) {
            showError('uploadMessage', '❌ Please login first.');
            return;
        }

        hideError('uploadMessage');
        setLoading('analyzeBtn', true);

        try {
            const response = await fetch(`${API_BASE}/api/v1/analyze/${currentDatasetId}/summary`, {
                headers: { 'Authorization': `Bearer ${getToken()}` }
            });

            if (response.ok) {
                const data = await response.json();
                displayAnalysisResults(data);
                updateDashboardOverview(data.summary);
                showDashboardSection('insights-section');
                showSuccess('uploadMessage', '✅ Analysis completed successfully!');
            } else {
                const errorData = await response.json();
                showError('uploadMessage', errorData.detail || 'Analysis failed');
            }
        } catch (error) {
            showError('uploadMessage', 'Network error during analysis. Check console for details.');
        } finally {
            setLoading('analyzeBtn', false);
        }
    });

    // Load Charts
    async function loadCharts(datasetId) {
        // Assuming backend has endpoints for charts, e.g., /visualization/bar/{datasetId}
        const chartTypes = ['bar', 'line', 'pie'];
        const container = document.getElementById('chartsContainer');
        container.innerHTML = '';
        for (const type of chartTypes) {
            try {
                const response = await fetch(`${API_BASE}/api/v1/visualization/${type}/${datasetId}`, {
                    headers: { 'Authorization': `Bearer ${getToken()}` }
                });
                if (response.ok) {
                    const img = document.createElement('img');
                    img.src = URL.createObjectURL(await response.blob());
                    img.className = 'w-full mb-4';
                    container.appendChild(img);
                }
            } catch (error) {
                console.error(`Failed to load ${type} chart`);
            }
        }
    }

    // Display Analysis Results
    function displayAnalysisResults(data) {
        console.log('Displaying analysis results:', data);

        if (!data || !data.summary) {
            console.error('Invalid analysis response:', data);
            showError('uploadMessage', '❌ Invalid analysis response from server');
            return;
        }

        try {
            // Store analysis data for report generation
            currentAnalysisData = data;
            
            const { summary, charts = [], insights = [] } = data;

            // Show download report button
            const downloadBtn = document.getElementById('downloadReportBtn');
            if (downloadBtn) {
                downloadBtn.classList.remove('hidden');
            }

            // Update summary cards
            const totalRowsEl = document.getElementById('totalRows');
            const totalColumnsEl = document.getElementById('totalColumns');
            const memoryUsageEl = document.getElementById('memoryUsage');
            const summaryCardsEl = document.getElementById('summaryCards');

            if (totalRowsEl && totalColumnsEl && memoryUsageEl && summaryCardsEl) {
                totalRowsEl.textContent = summary.total_rows?.toLocaleString() || '0';
                totalColumnsEl.textContent = summary.total_columns || '0';
                memoryUsageEl.textContent = summary.memory_usage_mb?.toFixed(2) || '0';
                summaryCardsEl.classList.remove('hidden');
                console.log('Summary cards updated');
            }

            displayImprovementSuggestions(summary);

            // Update column information
            const columnTagsEl = document.getElementById('columnTags');
            const columnInfoEl = document.getElementById('columnInfo');

            if (columnTagsEl && summary.column_names && summary.column_names.length > 0) {
                columnTagsEl.innerHTML = '';
                summary.column_names.forEach(col => {
                    const tag = document.createElement('span');
                    tag.className = 'bg-blue-100 text-blue-800 px-3 py-1 rounded-full text-sm';
                    tag.textContent = col;
                    columnTagsEl.appendChild(tag);
                });
                console.log('Column tags updated');
            }

            if (columnInfoEl) {
                columnInfoEl.classList.remove('hidden');
            }

            // Update data types table
            const dataTypesBodyEl = document.getElementById('dataTypesBody');
            if (dataTypesBodyEl && summary.column_names && summary.data_types) {
                dataTypesBodyEl.innerHTML = '';
                summary.column_names.forEach(col => {
                    const row = document.createElement('tr');
                    row.innerHTML = `
                        <td class="border border-gray-300 px-4 py-2">${col}</td>
                        <td class="border border-gray-300 px-4 py-2">${summary.data_types[col] || 'Unknown'}</td>
                    `;
                    dataTypesBodyEl.appendChild(row);
                });
                console.log('Data types table updated');
            }

            // Update insights
            const insightsListEl = document.getElementById('insightsList');
            const insightsSectionEl = document.getElementById('insightsSection');

            if (insightsListEl) {
                insightsListEl.innerHTML = '';
                if (insights && insights.length > 0) {
                    insights.forEach(insight => {
                        const item = document.createElement('div');
                        item.className = 'bg-gray-50 p-3 rounded-lg';
                        item.textContent = insight;
                        insightsListEl.appendChild(item);
                    });
                    console.log('Insights updated with', insights.length, 'items');
                } else {
                    const item = document.createElement('div');
                    item.className = 'bg-gray-50 p-3 rounded-lg';
                    item.textContent = 'No insights available for this dataset.';
                    insightsListEl.appendChild(item);
                    console.log('No insights available');
                }
            }

            if (insightsSectionEl) {
                insightsSectionEl.classList.remove('hidden');
            }

            // Display insights
            displayInsights(insights);

            // Populate chart controls
            populateChartControls(summary);

            // Display charts
            displayRecommendedRecharts(summary);

            console.log('Analysis results displayed successfully');

        } catch (error) {
            console.error('Error displaying analysis results:', error);
            showError('uploadMessage', '❌ Error displaying analysis results');
        }
    }

    // Populate Chart Controls

    function displayImprovementSuggestions(summary) {
        const panel = document.getElementById('improvementPanel');
        const list = document.getElementById('improvementList');
        const score = document.getElementById('improvementScore');
        if (!panel || !list || !score) {
            return;
        }

        const totalRows = Number(summary.total_rows || 0);
        const totalColumns = Number(summary.total_columns || 0);
        const missingInfo = summary.missing_values || {};
        const missingByColumn = missingInfo.missing_by_column || {};
        const missingPercent = missingInfo.missing_percentage || {};
        const duplicateInfo = summary.duplicates || {};
        const numericColumns = summary.numeric_columns || [];
        const categoricalColumns = summary.categorical_columns || [];
        const numericStats = summary.numeric_statistics || {};
        const suggestions = [];

        const missingColumns = Object.entries(missingByColumn)
            .filter(([, count]) => Number(count) > 0)
            .sort((a, b) => Number(b[1]) - Number(a[1]));
        const totalMissing = Number(missingInfo.total_missing || 0);
        if (totalMissing > 0) {
            const topMissing = missingColumns.slice(0, 3).map(([column, count]) => {
                const pct = missingPercent[column] ?? 0;
                return `${column} (${Number(count).toLocaleString()} missing, ${pct}%)`;
            }).join(', ');
            suggestions.push({
                title: 'Handle missing values',
                text: `${totalMissing.toLocaleString()} cells are missing. Start with ${topMissing || 'the affected columns'} before modeling or reporting.`
            });
        }

        const duplicateRows = Number(duplicateInfo.total_duplicate_rows || 0);
        if (duplicateRows > 0) {
            suggestions.push({
                title: 'Remove duplicate rows',
                text: `${duplicateRows.toLocaleString()} duplicate rows were found${duplicateInfo.duplicate_percentage ? ` (${duplicateInfo.duplicate_percentage}%)` : ''}. Remove or review them so totals and charts are not inflated.`
            });
        }

        if (numericColumns.length === 0) {
            suggestions.push({
                title: 'Add numeric fields',
                text: 'No numeric columns were detected, so trend, scatter, histogram, correlation, and prediction views will be limited.'
            });
        }

        if (categoricalColumns.length === 0) {
            suggestions.push({
                title: 'Add category fields',
                text: 'No text/category columns were detected, so grouped bar, pie, treemap, radar, and radial comparisons will be limited.'
            });
        }

        Object.entries(numericStats).slice(0, 4).forEach(([column, stats]) => {
            const mean = Number(stats.mean);
            const median = Number(stats.median);
            const std = Number(stats.std);
            if (Number.isFinite(mean) && Number.isFinite(median) && Number.isFinite(std) && std > 0) {
                const skewSignal = Math.abs(mean - median) / std;
                if (skewSignal > 0.8) {
                    suggestions.push({
                        title: `Check outliers in ${column}`,
                        text: `The mean and median are far apart, which can indicate skew or extreme values affecting summaries and charts.`
                    });
                }
            }
        });

        if (totalRows > 0 && totalRows < 30) {
            suggestions.push({
                title: 'Use more rows for stronger insights',
                text: 'This dataset is small, so patterns and predictions may be unstable. Add more records if available.'
            });
        }

        if (totalColumns > 20) {
            suggestions.push({
                title: 'Prioritize important columns',
                text: 'There are many columns. Group related fields and focus charts on the columns that answer your main question.'
            });
        }

        if (!suggestions.length) {
            suggestions.push({
                title: 'Dataset looks ready',
                text: 'No major missing-value, duplicate, or chart-readiness issues were detected from the summary.'
            });
            score.textContent = 'Looks Good';
            score.className = 'rounded-full bg-white px-3 py-1 text-sm font-semibold text-emerald-700';
        } else {
            score.textContent = `${suggestions.length} Suggestions`;
            score.className = 'rounded-full bg-white px-3 py-1 text-sm font-semibold text-amber-800';
        }

        list.innerHTML = '';
        suggestions.slice(0, 6).forEach((item) => {
            const row = document.createElement('div');
            row.className = 'rounded-xl border border-amber-100 bg-white px-4 py-3';
            row.innerHTML = `
                <div class="text-sm font-bold text-slate-900">${item.title}</div>
                <div class="mt-1 text-sm leading-6 text-slate-600">${item.text}</div>
            `;
            list.appendChild(row);
        });
        panel.classList.remove('hidden');
    }

    function updateChartControlOptions() {
        const xColumnSelect = document.getElementById('xColumn');
        const yColumnSelect = document.getElementById('yColumn');
        const chartTypeSelect = document.getElementById('chartType');
        const xColumnLabel = document.getElementById('xColumnLabel');
        const yColumnLabel = document.getElementById('yColumnLabel');

        if (!chartControlSummary || !xColumnSelect || !yColumnSelect || !chartTypeSelect || !xColumnLabel || !yColumnLabel) {
            return;
        }

        const chartType = chartTypeSelect.value;
        const columnNames = chartControlSummary.column_names || [];
        const dataTypes = chartControlSummary.data_types || {};
        const numericColumns = columnNames.filter(col => {
            const dtype = (dataTypes[col] || '').toLowerCase();
            return dtype.includes('int') || dtype.includes('float') || dtype.includes('number');
        });
        const categoricalColumns = columnNames.filter(col => !numericColumns.includes(col));

        const chartNeedsY = chartType !== 'histogram' && chartType !== 'heatmap';

        if (chartType === 'pie') {
            xColumnLabel.textContent = 'Category Column';
            yColumnLabel.textContent = 'Value Column';
        } else if (chartType === 'histogram') {
            xColumnLabel.textContent = 'Numeric Column';
            yColumnLabel.textContent = 'Not Used';
        } else if (chartType === 'heatmap') {
            xColumnLabel.textContent = 'Auto Numeric Columns';
            yColumnLabel.textContent = 'Not Used';
        } else if (chartType === 'scatter') {
            xColumnLabel.textContent = 'Numeric X Axis';
            yColumnLabel.textContent = 'Numeric Y Axis';
        } else if (chartType === 'line') {
            xColumnLabel.textContent = 'X Axis';
            yColumnLabel.textContent = 'Y Series';
        } else {
            xColumnLabel.textContent = 'X Column';
            yColumnLabel.textContent = 'Y Column';
        }

        let xOptions = columnNames;
        let yOptions = numericColumns;

        if (['pie', 'bar', 'radar', 'radial', 'treemap', 'composed'].includes(chartType)) {
            xOptions = categoricalColumns.length ? categoricalColumns : columnNames;
        }

        if (['histogram', 'scatter'].includes(chartType)) {
            xOptions = numericColumns;
        }

        if (chartType === 'heatmap') {
            xOptions = [];
            yOptions = [];
        }

        xColumnSelect.innerHTML = `<option value="">Select ${xColumnLabel.textContent}</option>`;
        yColumnSelect.innerHTML = `<option value="">Select ${yColumnLabel.textContent}</option>`;
        xColumnSelect.disabled = chartType === 'heatmap';
        yColumnSelect.disabled = !chartNeedsY;
        xColumnSelect.classList.toggle('bg-slate-100', xColumnSelect.disabled);
        yColumnSelect.classList.toggle('bg-slate-100', yColumnSelect.disabled);

        xOptions.forEach(col => {
            const option = document.createElement('option');
            option.value = col;
            option.textContent = col;
            xColumnSelect.appendChild(option);
        });

        yOptions.forEach(col => {
            const option = document.createElement('option');
            option.value = col;
            option.textContent = col;
            yColumnSelect.appendChild(option);
        });

        if (chartType === 'histogram' && xOptions[0]) {
            xColumnSelect.value = xOptions[0];
        }
    }

    function populateChartControls(summary) {
        const xColumnSelect = document.getElementById('xColumn');
        const yColumnSelect = document.getElementById('yColumn');
        const chartTypeSelect = document.getElementById('chartType');

        if (!xColumnSelect || !yColumnSelect || !chartTypeSelect) {
            console.warn('Chart control elements not found');
            return;
        }

        chartControlSummary = summary;
        updateChartControlOptions();
        chartTypeSelect.onchange = updateChartControlOptions;

        document.getElementById('chartControls').classList.remove('hidden');
    }

    function waitForRechartsRenderer() {
        if (window.renderRechartsChart) {
            return Promise.resolve();
        }
        return new Promise((resolve, reject) => {
            const timeout = setTimeout(() => reject(new Error('Recharts renderer did not load. Check your network connection.')), 8000);
            window.addEventListener('recharts-dashboard-ready', () => {
                clearTimeout(timeout);
                resolve();
            }, { once: true });
        });
    }

    async function fetchRechartsPayload(chartType, xColumn, yColumn, title) {
        const params = new URLSearchParams();
        params.set('chart_type', chartType);
        params.set('title', title || `${chartType.charAt(0).toUpperCase() + chartType.slice(1)} Chart`);
        if (xColumn) {
            params.set('x_column', xColumn);
        }
        if (yColumn) {
            if (chartType === 'line' || chartType === 'area') {
                params.append('y_columns', yColumn);
            } else {
                params.set('y_column', yColumn);
            }
        }

        const response = await fetch(`${API_BASE}/api/v1/visualize/${currentDatasetId}/recharts?${params.toString()}`, {
            method: 'POST',
            headers: { 'Authorization': `Bearer ${getToken()}` }
        });

        const data = await response.json();
        if (!response.ok) {
            throw new Error(data.detail || `Failed to generate chart (${response.status})`);
        }
        return data;
    }

    async function addRechartsCard(payload, explanation, prepend = false) {
        await waitForRechartsRenderer();
        const container = document.getElementById('chartsContainer');
        const chartDiv = document.createElement('div');
        chartDiv.className = 'bg-slate-50 p-4 rounded-xl border border-slate-200 shadow-sm';
        const mountId = `recharts-${Date.now()}-${Math.random().toString(16).slice(2)}`;
        const title = payload.title || `${payload.chart_type.charAt(0).toUpperCase() + payload.chart_type.slice(1)} Chart`;
        const seriesNames = (payload.series || []).map(item => item.name || item.key).filter(Boolean);
        const axisText = payload.chart_type === 'heatmap'
            ? 'Matrix: numeric column correlations'
            : payload.chart_type === 'pie'
                ? `Category: ${payload.x_column || 'N/A'} | Value: ${seriesNames.join(', ') || payload.y_column || 'N/A'}`
                : payload.chart_type === 'histogram'
                    ? `X axis: ${payload.source_column || payload.title || 'Selected numeric column'} | Y axis: Count`
                    : `X axis: ${payload.x_column || 'N/A'} | Y axis: ${seriesNames.join(', ') || payload.y_column || 'N/A'}`;

        chartDiv.innerHTML = `
            <div class="mb-3 flex items-start justify-between gap-3">
                <div>
                    <h4 class="font-semibold capitalize text-slate-900">${escapeHtml(title)}</h4>
                    <div class="mt-1 text-xs uppercase tracking-[0.16em] text-slate-500">${escapeHtml(payload.chart_type)} chart</div>
                    <div class="mt-2 text-sm font-semibold text-slate-700">${escapeHtml(axisText)}</div>
                </div>
            </div>
            <div class="overflow-hidden rounded-xl border border-slate-200 bg-white p-3">
                <div id="${mountId}" class="h-[520px] w-full"></div>
            </div>
            <div class="mt-3 rounded-lg border-l-4 border-cyan-500 bg-cyan-50 p-3">
                <p class="text-sm text-cyan-900"><strong>About this chart:</strong> ${escapeHtml(explanation || payload.description || 'This chart visualizes your selected data.')}</p>
            </div>
        `;

        if (prepend && container.firstChild) {
            container.insertBefore(chartDiv, container.firstChild);
        } else {
            container.appendChild(chartDiv);
        }

        window.renderRechartsChart(document.getElementById(mountId), payload);
    }

    function getRecommendedChartRequests(summary) {
        const columnNames = summary.column_names || [];
        const dataTypes = summary.data_types || {};
        const numericColumns = columnNames.filter(isNumericColumn);
        const categoricalColumns = columnNames.filter(col => !numericColumns.includes(col));
        const categoryColumn = categoricalColumns[0] || columnNames.find(col => col !== numericColumns[0]);
        const firstNumeric = numericColumns[0];
        const secondNumeric = numericColumns[1];

        const requests = [];
        if (categoryColumn && firstNumeric) {
            requests.push({ chartType: 'bar', xColumn: categoryColumn, yColumn: firstNumeric, title: `Top ${categoryColumn} by ${firstNumeric}` });
            requests.push({ chartType: 'pie', xColumn: categoryColumn, yColumn: firstNumeric, title: `${firstNumeric} Share by ${categoryColumn}` });
            requests.push({ chartType: 'treemap', xColumn: categoryColumn, yColumn: firstNumeric, title: `${firstNumeric} Treemap` });
        }
        if (columnNames[0] && firstNumeric) {
            requests.push({ chartType: 'line', xColumn: columnNames[0], yColumn: firstNumeric, title: `${firstNumeric} Trend` });
            requests.push({ chartType: 'area', xColumn: columnNames[0], yColumn: firstNumeric, title: `${firstNumeric} Area Trend` });
        }
        if (firstNumeric) {
            requests.push({ chartType: 'histogram', xColumn: firstNumeric, title: `${firstNumeric} Distribution` });
        }
        if (firstNumeric && secondNumeric) {
            requests.push({ chartType: 'scatter', xColumn: firstNumeric, yColumn: secondNumeric, title: `${firstNumeric} vs ${secondNumeric}` });
            requests.push({ chartType: 'heatmap', title: 'Correlation Heatmap' });
        }
        return requests.slice(0, 6);
    }

    async function displayRecommendedRecharts(summary) {
        const container = document.getElementById('chartsContainer');
        container.innerHTML = '';
        const requests = getRecommendedChartRequests(summary || chartControlSummary || {});

        if (!requests.length) {
            container.innerHTML = '<p class="text-gray-500">No chartable columns available for this dataset.</p>';
            return;
        }

        for (const request of requests) {
            try {
                const payload = await fetchRechartsPayload(request.chartType, request.xColumn, request.yColumn, request.title);
                await addRechartsCard(payload, generateChartExplanation(request.chartType, request.xColumn, request.yColumn));
            } catch (error) {
                console.warn(`Skipping recommended ${request.chartType} chart:`, error.message);
            }
        }

        if (!container.children.length) {
            container.innerHTML = '<p class="text-gray-500">No charts could be generated for this dataset.</p>';
        }
    }

    // Generate Custom Chart
    document.getElementById('generateChartBtn').addEventListener('click', async () => {
        hideError('chartMessage');
        const chartType = document.getElementById('chartType').value;
        const xColumn = document.getElementById('xColumn').value;
        const yColumn = document.getElementById('yColumn').value;

        const validationMessage = validateCustomChartSelection(chartType, xColumn, yColumn);
        if (validationMessage) {
            showError('chartMessage', validationMessage);
            return;
        }

        setLoading('generateChartBtn', true);

        try {
            const title = `Custom ${chartType.charAt(0).toUpperCase() + chartType.slice(1)} Chart`;
            const payload = await fetchRechartsPayload(chartType, xColumn, yColumn, title);
            await addRechartsCard(payload, generateChartExplanation(chartType, xColumn, yColumn), true);
            showDashboardSection('charts-section');
            showSuccess('chartMessage', 'Custom chart generated successfully!');
        } catch (error) {
            showError('chartMessage', error.message || 'Network error while generating chart');
        } finally {
            setLoading('generateChartBtn', false);
        }
    });

    // Display Charts
    function displayCharts(chartPaths) {
        const container = document.getElementById('chartsContainer');
        container.innerHTML = '';

        if (chartPaths.length === 0) {
            container.innerHTML = '<p class="text-gray-500">No charts available for this dataset.</p>';
            return;
        }

        const chartDescriptions = {
            'bar': 'Shows distribution and comparison of values across categories.',
            'line': 'Displays trends and changes in data over a sequence.',
            'pie': 'Represents proportions and percentages of a whole.',
            'scatter': 'Reveals relationships and correlations between variables.',
            'histogram': 'Shows frequency distribution of data in bins.'
        };

        chartPaths.forEach((chartPath) => {
            const chartDiv = document.createElement('div');
            chartDiv.className = 'bg-gray-50 p-4 rounded-xl border border-slate-200 shadow-sm';

            const filename = chartPath.split('/').pop();
            let chartType = 'chart';
            if (filename.includes('bar')) chartType = 'bar';
            else if (filename.includes('line')) chartType = 'line';
            else if (filename.includes('pie')) chartType = 'pie';
            else if (filename.includes('scatter')) chartType = 'scatter';
            else if (filename.includes('histogram')) chartType = 'histogram';

            const description = chartDescriptions[chartType] || 'This chart provides visual insights into your data.';
            const lowerPath = chartPath.toLowerCase();
            const isImage = ['.png', '.jpg', '.jpeg', '.gif', '.webp', '.svg'].some(ext => lowerPath.endsWith(ext));
            const mediaMarkup = isImage
                ? `<div class="flex items-center justify-center overflow-hidden rounded-xl border border-slate-200 bg-white p-3 min-h-[420px]">
                        <img src="${API_BASE}${chartPath}" alt="${chartType} chart" class="max-h-[560px] w-full object-contain" loading="lazy"
                             onerror="this.outerHTML='<div class=&quot;text-gray-500 p-4&quot;>Chart could not be loaded</div>'">
                   </div>`
                : `<div class="overflow-hidden rounded-xl border border-slate-200 bg-white">
                        <iframe src="${API_BASE}${chartPath}" title="Chart" class="w-full h-[480px] border-0"
                                onerror="this.outerHTML='<div class=&quot;text-gray-500 p-4&quot;>Chart could not be loaded</div>'"></iframe>
                   </div>`;

            chartDiv.innerHTML = `
                <h4 class="font-semibold mb-3 capitalize">${chartType} Chart</h4>
                ${mediaMarkup}
                <div class="mt-3 p-3 bg-green-50 rounded border-l-4 border-green-500">
                    <p class="text-sm text-green-800"><strong>About this chart:</strong> ${description}</p>
                </div>
            `;
            container.appendChild(chartDiv);
        });
    }

    // Display Insights
    function displayInsights(insights) {
        const container = document.getElementById('insightsList');
        if (!container) {
            console.warn('Insights container not found');
            return;
        }

        container.innerHTML = '';

        if (!insights || insights.length === 0) {
            container.innerHTML = '<p class="text-gray-500">No insights available</p>';
            return;
        }

        insights.forEach(insight => {
            const insightDiv = document.createElement('div');
            insightDiv.className = 'bg-blue-50 p-3 rounded-lg border-l-4 border-blue-500';
            insightDiv.innerHTML = `
                <div class="text-sm text-blue-800">${insight}</div>
            `;
            container.appendChild(insightDiv);
        });
    }

    // AI Query
    document.getElementById('askBtn').addEventListener('click', async () => {
        showDashboardSection('ai-query-section');
        const query = document.getElementById('queryInput').value.trim();
        const aiResponseEl = document.getElementById('aiResponse');
        const aiResponseTextEl = document.getElementById('aiResponseText');
        const aiResponseSourceEl = document.getElementById('aiResponseSource');
        aiResponseEl.classList.remove('hidden');

        if (!query) {
            aiResponseSourceEl.textContent = 'Dataset assistant';
            aiResponseTextEl.textContent = 'Please enter a question.';
            return;
        }

        if (!currentDatasetId) {
            aiResponseSourceEl.textContent = 'Dataset assistant';
            aiResponseTextEl.textContent = 'Please upload and analyze a dataset first.';
            return;
        }

        aiResponseSourceEl.textContent = 'Thinking';
        aiResponseTextEl.textContent = 'Checking the uploaded dataset...';

        try {
            const response = await fetch(`${API_BASE}/api/v1/ai/ask`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${getToken()}`
                },
                body: JSON.stringify({
                    question: query,
                    dataset_id: currentDatasetId,
                    use_ai_api: true
                })
            });

            const data = await response.json();
            if (response.ok) {
                aiResponseSourceEl.textContent = data.method === 'ai' ? 'OpenAI + dataset context' : 'Dataset assistant';
                aiResponseTextEl.textContent = data.response || 'No response returned.';
            } else {
                aiResponseSourceEl.textContent = 'Request error';
                aiResponseTextEl.textContent = data.detail || 'Failed to get response';
            }
        } catch (error) {
            aiResponseSourceEl.textContent = 'Network error';
            aiResponseTextEl.textContent = 'Could not reach the server. Please try again.';
        }
    });

    // Download Report
    document.getElementById('downloadReportBtn').addEventListener('click', async () => {
        if (!currentDatasetId || !currentAnalysisData) {
            showError('uploadMessage', 'No analysis data available. Please analyze a dataset first.');
            return;
        }

        setLoading('downloadReportBtn', true);

        try {
            const response = await fetch(`${API_BASE}/api/v1/analyze/${currentDatasetId}/report`, {
                headers: { 'Authorization': `Bearer ${getToken()}` }
            });

            if (response.ok) {
                // Get the blob and create download link
                const blob = await response.blob();
                const url = window.URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = `data_analysis_report_${currentDatasetId}.pdf`;
                document.body.appendChild(a);
                a.click();
                window.URL.revokeObjectURL(url);
                document.body.removeChild(a);
                showSuccess('uploadMessage', '✅ Report downloaded successfully!');
            } else {
                const errorData = await response.json();
                showError('uploadMessage', errorData.detail || 'Failed to generate report');
            }
        } catch (error) {
            showError('uploadMessage', 'Error downloading report: ' + error.message);
        } finally {
            setLoading('downloadReportBtn', false);
        }
    });
}


