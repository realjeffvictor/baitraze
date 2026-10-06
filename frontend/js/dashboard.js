const API_BASE = "https://baitraze.onrender.com";
const token = localStorage.getItem("token");
const state = { projects: [], projectId: null, report: null, toastTimer: null };

const elements = {
    emptyState: document.getElementById("empty-state"),
    workspace: document.getElementById("workspace-content"),
    projectList: document.getElementById("project-list"),
    projectPicker: document.getElementById("project-picker"),
    projectName: document.getElementById("selected-project-name"),
    totalExpenses: document.getElementById("total-expenses"),
    totalPayments: document.getElementById("total-payments"),
    balance: document.getElementById("project-balance"),
    expenseList: document.getElementById("expense-list"),
    expenseCount: document.getElementById("expense-count"),
    breakdown: document.getElementById("category-breakdown"),
    expenseProjectLabel: document.getElementById("expense-project-label"),
    reportTitle: document.getElementById("report-title"),
    reportContent: document.getElementById("report-content"),
    projectStatus: document.getElementById("project-status"),
    toast: document.getElementById("toast")
};

const currency = new Intl.NumberFormat(undefined, { style: "currency", currency: "USD" });

if (!token) {
    window.location.replace("index.html");
} else {
    bindEvents();
    loadProjects();
}

function bindEvents() {
    document.getElementById("logout-button").addEventListener("click", () => {
        localStorage.removeItem("token");
        localStorage.removeItem("activeProjectId");
        window.location.replace("index.html");
    });
    ["sidebar-create-project", "top-create-project", "empty-create-project"].forEach((id) => {
        document.getElementById(id).addEventListener("click", () => document.getElementById("project-dialog").showModal());
    });
    document.getElementById("project-form").addEventListener("submit", createProject);
    document.getElementById("expense-form").addEventListener("submit", saveExpense);
    document.getElementById("project-picker").addEventListener("change", (event) => selectProject(Number(event.target.value)));
    document.getElementById("add-expense-button").addEventListener("click", () => {
        const project = activeProject();
        if (!project) return;
        elements.expenseProjectLabel.textContent = project.name;
        document.getElementById("expense-dialog").showModal();
    });
    ["view-report-button", "breakdown-report-button"].forEach((id) => {
        document.getElementById(id).addEventListener("click", openReport);
    });
    document.getElementById("download-pdf-button").addEventListener("click", downloadPdf);
    document.querySelectorAll("[data-close-dialog]").forEach((button) => {
        button.addEventListener("click", () => document.getElementById(button.dataset.closeDialog).close());
    });
}

async function request(path, options = {}) {
    let response;
    try {
        response = await fetch(`${API_BASE}${path}`, {
            method: options.method || "GET",
            headers: { Authorization: `Bearer ${token}`, ...(options.body ? { "Content-Type": "application/json" } : {}) },
            ...(options.body ? { body: JSON.stringify(options.body) } : {})
        });
    } catch {
        throw new Error("Could not reach the API. Check your connection and try again.");
    }
    const text = await response.text();
    let result = {};
    if (text) {
        try { result = JSON.parse(text); } catch { result = { detail: text }; }
    }
    if (!response.ok) {
        if (response.status === 401) {
            localStorage.removeItem("token");
            window.location.replace("index.html");
        }
        const detail = result.detail;
        const message = Array.isArray(detail) ? detail.map((item) => item.msg).join(" ") : detail;
        throw new Error(message || `Request failed (${response.status}).`);
    }
    return result;
}

async function loadProjects(preferredId = null) {
    try {
        setStatus("Loading projects...");
        state.projects = await request("/projects");
        const storedId = preferredId ?? Number(localStorage.getItem("activeProjectId"));
        const selected = state.projects.find((project) => project.id === storedId) || state.projects[0];
        state.projectId = selected ? selected.id : null;
        renderProjectNavigation();
        if (!selected) {
            elements.workspace.hidden = true;
            elements.emptyState.hidden = false;
            setStatus("");
            return;
        }
        elements.emptyState.hidden = true;
        elements.workspace.hidden = false;
        renderProjectPicker();
        localStorage.setItem("activeProjectId", String(selected.id));
        await loadReportData();
    } catch (error) {
        setStatus("");
        showToast(error.message);
    }
}

function renderProjectNavigation() {
    elements.projectList.replaceChildren();
    if (!state.projects.length) {
        const empty = document.createElement("p");
        empty.className = "project-list-empty";
        empty.textContent = "No projects yet";
        elements.projectList.append(empty);
        return;
    }
    state.projects.forEach((project) => {
        const button = document.createElement("button");
        button.className = `project-nav-item${project.id === state.projectId ? " is-selected" : ""}`;
        button.type = "button";
        button.textContent = project.name;
        button.title = project.name;
        button.addEventListener("click", () => selectProject(project.id));
        elements.projectList.append(button);
    });
}

function renderProjectPicker() {
    elements.projectPicker.replaceChildren();
    state.projects.forEach((project) => {
        const option = document.createElement("option");
        option.value = String(project.id);
        option.textContent = project.name;
        option.selected = project.id === state.projectId;
        elements.projectPicker.append(option);
    });
}

function selectProject(projectId) {
    if (!state.projects.some((project) => project.id === projectId)) return;
    state.projectId = projectId;
    localStorage.setItem("activeProjectId", String(projectId));
    renderProjectNavigation();
    renderProjectPicker();
    loadReportData();
}

function activeProject() {
    return state.projects.find((project) => project.id === state.projectId);
}

async function loadReportData() {
    const project = activeProject();
    if (!project) return;
    elements.projectName.textContent = project.name;
    setStatus("Updating...");
    try {
        const report = await request(`/reports/project/${project.id}`);
        if (report.error) throw new Error(report.error);
        state.report = report;
        renderDashboard(report);
        setStatus("");
    } catch (error) {
        setStatus("");
        showToast(error.message);
    }
}

function renderDashboard(report) {
    const summary = report.summary || {};
    const expenses = report.expenses || [];
    elements.totalExpenses.textContent = currency.format(Number(summary.total_expense) || 0);
    elements.totalPayments.textContent = currency.format(Number(summary.total_payment) || 0);
    elements.balance.textContent = currency.format(Number(summary.balance) || 0);
    elements.expenseCount.textContent = `${expenses.length} ${expenses.length === 1 ? "entry" : "entries"}`;
    elements.expenseList.replaceChildren();
    const recent = [...expenses].sort((left, right) => (right.created_at || "").localeCompare(left.created_at || "")).slice(0, 6);
    if (!recent.length) {
        const empty = document.createElement("p");
        empty.className = "list-empty";
        empty.textContent = "No expenses have been recorded for this project.";
        elements.expenseList.append(empty);
    } else {
        recent.forEach((expense, index) => elements.expenseList.append(createExpenseRow(expense, index)));
    }
    renderBreakdown(report.item_breakdown || {});
}

function createExpenseRow(expense, index) {
    const row = document.createElement("article");
    row.className = "expense-row";
    const main = document.createElement("div");
    main.className = "expense-main";
    const symbol = document.createElement("span");
    symbol.className = "expense-symbol";
    symbol.setAttribute("aria-hidden", "true");
    symbol.textContent = String(index + 1).padStart(2, "0");
    const copy = document.createElement("div");
    copy.className = "expense-copy";
    const name = document.createElement("strong");
    name.textContent = expense.item_name || "Expense";
    const meta = document.createElement("span");
    meta.textContent = `${expense.category || "Uncategorised"} · ${formatDate(expense.created_at)}`;
    copy.append(name, meta);
    main.append(symbol, copy);
    const amount = document.createElement("span");
    amount.className = "expense-amount";
    amount.textContent = currency.format((Number(expense.quantity) || 0) * (Number(expense.unit_price) || 0));
    row.append(main, amount);
    return row;
}

function renderBreakdown(itemBreakdown) {
    elements.breakdown.replaceChildren();
    const entries = Object.entries(itemBreakdown).sort((left, right) => right[1].total_cost - left[1].total_cost).slice(0, 5);
    if (!entries.length) {
        const empty = document.createElement("p");
        empty.className = "breakdown-empty";
        empty.textContent = "Your cost breakdown will appear here.";
        elements.breakdown.append(empty);
        return;
    }
    const highest = Math.max(...entries.map(([, value]) => Number(value.total_cost) || 0), 1);
    entries.forEach(([name, values]) => {
        const row = document.createElement("div");
        row.className = "category-row";
        const heading = document.createElement("div");
        heading.className = "category-row-heading";
        const label = document.createElement("span");
        label.textContent = name;
        const amount = document.createElement("strong");
        amount.textContent = currency.format(Number(values.total_cost) || 0);
        heading.append(label, amount);
        const track = document.createElement("div");
        track.className = "category-track";
        const fill = document.createElement("div");
        fill.className = "category-fill";
        fill.style.width = `${Math.max(4, (Number(values.total_cost) / highest) * 100)}%`;
        track.append(fill);
        row.append(heading, track);
        elements.breakdown.append(row);
    });
}

async function createProject(event) {
    event.preventDefault();
    const form = event.currentTarget;
    const submit = form.querySelector('[type="submit"]');
    submit.disabled = true;
    try {
        const result = await request("/projects", { method: "POST", body: { name: new FormData(form).get("name").trim() } });
        form.reset();
        document.getElementById("project-dialog").close();
        showToast("Project created.");
        await loadProjects(result.project_id);
    } catch (error) {
        showToast(error.message);
    } finally {
        submit.disabled = false;
    }
}

async function saveExpense(event) {
    event.preventDefault();
    const project = activeProject();
    if (!project) return showToast("Create or select a project first.");
    const form = event.currentTarget;
    const values = new FormData(form);
    const submit = form.querySelector('[type="submit"]');
    const params = new URLSearchParams({ project_id: String(project.id), item_name: String(values.get("item_name")).trim(), quantity: String(values.get("quantity")), unit_price: String(values.get("unit_price")), category: String(values.get("category")) });
    submit.disabled = true;
    try {
        await request(`/expenses?${params}`, { method: "POST" });
        form.reset();
        document.getElementById("expense-dialog").close();
        showToast("Expense saved.");
        await loadReportData();
    } catch (error) {
        showToast(error.message);
    } finally {
        submit.disabled = false;
    }
}

async function openReport() {
    const project = activeProject();
    if (!project) return showToast("Create a project to view its report.");
    elements.reportTitle.textContent = `${project.name} report`;
    elements.reportContent.textContent = "Loading report...";
    document.getElementById("report-dialog").showModal();
    try {
        const report = await request(`/reports/project/${project.id}`);
        if (report.error) throw new Error(report.error);
        renderReport(report);
    } catch (error) {
        elements.reportContent.textContent = error.message;
    }
}

function renderReport(report) {
    elements.reportContent.replaceChildren();
    const summary = report.summary || {};
    const metrics = document.createElement("div");
    metrics.className = "report-metrics";
    [["Expenses", summary.total_expense], ["Payments", summary.total_payment], ["Net position", summary.balance]].forEach(([label, value]) => {
        const metric = document.createElement("div");
        metric.className = "report-metric";
        const name = document.createElement("span");
        name.textContent = label;
        const amount = document.createElement("strong");
        amount.textContent = currency.format(Number(value) || 0);
        metric.append(name, amount);
        metrics.append(metric);
    });
    elements.reportContent.append(metrics);
    appendReportLines("Expenses", (report.expenses || []).map((expense) => [`${expense.item_name} · ${expense.category || "Uncategorised"}`, currency.format((Number(expense.quantity) || 0) * (Number(expense.unit_price) || 0))]));
    appendReportLines("Payments", (report.payments || []).map((payment) => [payment.method || "Payment", currency.format(Number(payment.amount) || 0)]));
}

function appendReportLines(title, rows) {
    const heading = document.createElement("h3");
    heading.className = "report-subheading";
    heading.textContent = title;
    elements.reportContent.append(heading);
    if (!rows.length) {
        const empty = document.createElement("p");
        empty.className = "report-empty";
        empty.textContent = `No ${title.toLowerCase()} recorded.`;
        elements.reportContent.append(empty);
        return;
    }
    rows.forEach(([label, amount]) => {
        const line = document.createElement("div");
        line.className = "report-line";
        const name = document.createElement("span");
        name.textContent = label;
        const value = document.createElement("strong");
        value.textContent = amount;
        line.append(name, value);
        elements.reportContent.append(line);
    });
}

async function downloadPdf() {
    const project = activeProject();
    if (!project) return showToast("Create a project to download its report.");
    setStatus("Preparing PDF...");
    try {
        const response = await fetch(`${API_BASE}/pdf/project/${project.id}`, { headers: { Authorization: `Bearer ${token}` } });
        if (!response.ok) {
            const error = await response.json().catch(() => ({}));
            throw new Error(error.detail || `PDF request failed (${response.status}).`);
        }
        const url = URL.createObjectURL(await response.blob());
        const link = document.createElement("a");
        link.href = url;
        link.download = `${project.name.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "") || "project"}-report.pdf`;
        document.body.append(link);
        link.click();
        link.remove();
        URL.revokeObjectURL(url);
        showToast("PDF report downloaded.");
    } catch (error) {
        showToast(error.message || "Could not download the PDF report.");
    } finally {
        setStatus("");
    }
}

function formatDate(value) {
    if (!value) return "Date not available";
    const date = new Date(value);
    return Number.isNaN(date.getTime()) ? "Date not available" : new Intl.DateTimeFormat(undefined, { month: "short", day: "numeric", year: "numeric" }).format(date);
}

function setStatus(message) { elements.projectStatus.textContent = message; }

function showToast(message) {
    elements.toast.textContent = message;
    elements.toast.classList.add("is-visible");
    clearTimeout(state.toastTimer);
    state.toastTimer = setTimeout(() => elements.toast.classList.remove("is-visible"), 3600);
}