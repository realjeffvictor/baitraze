const API_BASE = window.BAITRAZE_API_URL || (location.hostname === "localhost" || location.hostname === "127.0.0.1" ? "http://127.0.0.1:8000" : "https://baitraze.onrender.com");
const token = localStorage.getItem("token");
const state = { projects: [], projectId: null, role: null, report: null, supplierItems: [], personalExpenses: [], editingPersonalExpenseId: null, reportRequestId: 0, reportSearchTimer: null, toastTimer: null };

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
    invitationInbox: document.getElementById("invitation-inbox"),
    invitationList: document.getElementById("invitation-list"),
    supplierWorkspace: document.getElementById("supplier-workspace"),
    supplierItemList: document.getElementById("supplier-item-list"),
    toast: document.getElementById("toast")
};

const supportedCurrencies = new Set(["USD", "NGN", "GBP", "EUR", "JPY", "CNY"]);

function formatCurrency(amount) {
    const code = activeProject()?.currency;
    const currencyCode = supportedCurrencies.has(code) ? code : "USD";
    return new Intl.NumberFormat(undefined, { style: "currency", currency: currencyCode }).format(Number(amount) || 0);
}

if (!token) {
    window.location.replace("index.html");
} else {
    document.querySelector('#personal-expense-form [name="spent_at"]').value = new Date().toISOString().slice(0, 10);
    bindEvents();
    loadProjects();
    loadInvitations();
    loadSupplierItems();
    loadPersonalExpenses();
}

function bindEvents() {
    document.getElementById("logout-button").addEventListener("click", () => {
        localStorage.removeItem("token");
        localStorage.removeItem("activeProjectId");
        window.location.replace("index.html");
    });
    document.getElementById("projects-nav-link").addEventListener("click", () => setActiveView("projects"));
    document.getElementById("personal-nav-link").addEventListener("click", () => setActiveView("personal"));
    window.addEventListener("hashchange", () => setActiveView(location.hash === "#personal-spending" ? "personal" : "projects"));
    setActiveView(location.hash === "#personal-spending" ? "personal" : "projects");
    ["sidebar-create-project", "top-create-project", "empty-create-project"].forEach((id) => {
        document.getElementById(id).addEventListener("click", () => document.getElementById("project-dialog").showModal());
    });
    document.getElementById("project-form").addEventListener("submit", createProject);
    document.getElementById("expense-form").addEventListener("submit", saveExpense);
    document.getElementById("invite-form").addEventListener("submit", sendInvitation);
    document.getElementById("payment-form").addEventListener("submit", savePayment);
    document.getElementById("expense-category").addEventListener("change", toggleCustomCategory);
    document.getElementById("invite-role").addEventListener("change", toggleSupplierInviteItem);
    document.getElementById("invitation-list").addEventListener("click", handleInvitationAction);
    document.getElementById("supplier-item-list").addEventListener("click", handleSupplierReview);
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
    document.getElementById("report-period").addEventListener("change", refreshReport);
    document.getElementById("report-category").addEventListener("change", refreshReport);
    document.getElementById("apply-report-filters").addEventListener("click", () => {
        clearTimeout(state.reportSearchTimer);
        refreshReport();
    });
    document.getElementById("report-view").addEventListener("change", () => {
        if (state.report) renderReport(state.report);
    });
    document.getElementById("report-item").addEventListener("input", () => {
        clearTimeout(state.reportSearchTimer);
        state.reportSearchTimer = setTimeout(refreshReport, 250);
    });
    document.getElementById("download-pdf-button").addEventListener("click", downloadPdf);
    document.getElementById("manage-access-button").addEventListener("click", openAccessDialog);
    document.getElementById("record-payment-button").addEventListener("click", openPaymentDialog);
    document.getElementById("print-report-button").addEventListener("click", () => window.print());
    document.getElementById("personal-expense-form").addEventListener("submit", savePersonalExpense);
    document.getElementById("personal-expense-list").addEventListener("click", deletePersonalExpense);
    document.getElementById("personal-expense-list").addEventListener("click", editPersonalExpense);
    document.getElementById("cancel-personal-expense-edit").addEventListener("click", cancelPersonalExpenseEdit);
    document.getElementById("refresh-personal-insights").addEventListener("click", () => loadSpendingInsights("personal"));
    document.getElementById("refresh-project-insights").addEventListener("click", () => loadSpendingInsights("project"));
    document.querySelectorAll("[data-close-dialog]").forEach((button) => {
        button.addEventListener("click", () => document.getElementById(button.dataset.closeDialog).close());
    });
}

async function loadPersonalExpenses() {
    try {
        const [expenses, summary] = await Promise.all([
            request("/personal-expenses"),
            request("/personal-expenses/summary"),
        ]);
        renderPersonalExpenses(expenses, summary);
    } catch (error) {
        showToast(error.message);
    }
}

function renderPersonalExpenses(expenses, summary) {
    state.personalExpenses = expenses;
    const count = document.getElementById("personal-expense-count");
    const summaryElement = document.getElementById("personal-expense-summary");
    const list = document.getElementById("personal-expense-list");
    count.textContent = `${summary.count} ${summary.count === 1 ? "entry" : "entries"}`;
    summaryElement.replaceChildren();
    (summary.by_currency || []).forEach((currencySummary) => {
        const line = document.createElement("p");
        line.textContent = `${formatCurrencyFor(currencySummary.this_month, currencySummary.currency)} this month · ${formatCurrencyFor(currencySummary.total, currencySummary.currency)} total`;
        summaryElement.append(line);
    });
    if (!summary.by_currency?.length) {
        const emptySummary = document.createElement("p");
        emptySummary.textContent = "No personal spending recorded yet.";
        summaryElement.append(emptySummary);
    }
    list.replaceChildren();
    if (!expenses.length) {
        const empty = document.createElement("p");
        empty.className = "list-empty";
        empty.textContent = "Your personal entries will appear here.";
        list.append(empty);
        return;
    }
    expenses.slice(0, 8).forEach((expense) => {
        const row = document.createElement("article");
        row.className = "personal-expense-row";
        const copy = document.createElement("div");
        const title = document.createElement("strong");
        title.textContent = expense.category;
        const detail = document.createElement("span");
        detail.textContent = `${expense.description || "Personal expense"} · ${new Date(expense.spent_at).toLocaleDateString()}`;
        copy.append(title, detail);
        const amount = document.createElement("strong");
        amount.textContent = formatCurrencyFor(expense.amount, expense.currency);
        const actions = document.createElement("div");
        actions.className = "personal-expense-actions";
        const edit = document.createElement("button");
        edit.className = "personal-expense-edit";
        edit.type = "button";
        edit.dataset.editExpenseId = String(expense.id);
        edit.setAttribute("aria-label", `Edit ${expense.category} expense`);
        edit.title = "Edit expense";
        edit.textContent = "Edit";
        const remove = document.createElement("button");
        remove.className = "personal-expense-delete";
        remove.type = "button";
        remove.dataset.expenseId = String(expense.id);
        remove.setAttribute("aria-label", `Delete ${expense.category} expense`);
        remove.title = "Delete expense";
        remove.textContent = "×";
        actions.append(edit, remove);
        row.append(copy, amount, actions);
        list.append(row);
    });
}

async function savePersonalExpense(event) {
    event.preventDefault();
    const form = event.currentTarget;
    const values = new FormData(form);
    const submit = form.querySelector('[type="submit"]');
    submit.disabled = true;
    try {
        await request(state.editingPersonalExpenseId
            ? `/personal-expenses/${state.editingPersonalExpenseId}`
            : "/personal-expenses", {
            method: state.editingPersonalExpenseId ? "PUT" : "POST",
            body: {
                amount: values.get("amount"),
                currency: values.get("currency"),
                category: String(values.get("category")).trim(),
                description: String(values.get("description")).trim() || null,
                spent_at: `${values.get("spent_at")}T12:00:00`,
            },
        });
        form.reset();
        state.editingPersonalExpenseId = null;
        document.getElementById("personal-expense-submit").textContent = "Add expense";
        document.getElementById("cancel-personal-expense-edit").hidden = true;
        form.elements.spent_at.value = new Date().toISOString().slice(0, 10);
        showToast("Personal expense saved.");
        await loadPersonalExpenses();
    } catch (error) {
        showToast(error.message);
    } finally {
        submit.disabled = false;
    }
}

function editPersonalExpense(event) {
    const button = event.target.closest("button[data-edit-expense-id]");
    if (!button) return;
    const expense = state.personalExpenses.find((item) => item.id === Number(button.dataset.editExpenseId));
    if (!expense) return;
    const form = document.getElementById("personal-expense-form");
    state.editingPersonalExpenseId = expense.id;
    form.elements.amount.value = expense.amount;
    form.elements.currency.value = expense.currency;
    form.elements.category.value = expense.category;
    form.elements.description.value = expense.description || "";
    form.elements.spent_at.value = expense.spent_at.slice(0, 10);
    document.getElementById("personal-expense-submit").textContent = "Save changes";
    document.getElementById("cancel-personal-expense-edit").hidden = false;
    form.elements.amount.focus();
}

function cancelPersonalExpenseEdit() {
    state.editingPersonalExpenseId = null;
    const form = document.getElementById("personal-expense-form");
    form.reset();
    form.elements.spent_at.value = new Date().toISOString().slice(0, 10);
    document.getElementById("personal-expense-submit").textContent = "Add expense";
    document.getElementById("cancel-personal-expense-edit").hidden = true;
}

async function deletePersonalExpense(event) {
    const button = event.target.closest("button[data-expense-id]");
    if (!button) return;
    try {
        await request(`/personal-expenses/${button.dataset.expenseId}`, { method: "DELETE" });
        showToast("Personal expense deleted.");
        if (state.editingPersonalExpenseId === Number(button.dataset.expenseId)) cancelPersonalExpenseEdit();
        await loadPersonalExpenses();
    } catch (error) {
        showToast(error.message);
    }
}

function setActiveView(view) {
    const isPersonal = view === "personal";
    const projectsLink = document.getElementById("projects-nav-link");
    const personalLink = document.getElementById("personal-nav-link");
    document.getElementById("overview").dataset.view = isPersonal ? "personal" : "projects";
    document.getElementById("personal-spending-page").hidden = !isPersonal;
    document.getElementById("page-title").textContent = isPersonal ? "Personal spending" : "Projects";
    projectsLink.classList.toggle("is-active", !isPersonal);
    personalLink.classList.toggle("is-active", isPersonal);
    if (isPersonal) {
        projectsLink.removeAttribute("aria-current");
        personalLink.setAttribute("aria-current", "page");
    } else {
        personalLink.removeAttribute("aria-current");
        projectsLink.setAttribute("aria-current", "page");
    }
    document.querySelectorAll(".project-create-control").forEach((control) => {
        control.hidden = isPersonal || (Boolean(state.projectId) && state.role !== "owner");
    });
    const expectedHash = isPersonal ? "#personal-spending" : "#projects";
    if (location.hash !== expectedHash) history.replaceState(null, "", expectedHash);
}

async function loadSpendingInsights(scope) {
    const isProject = scope === "project";
    const project = isProject ? activeProject() : null;
    if (isProject && !project) return showToast("Select a project to generate its insights.");
    const button = document.getElementById(isProject ? "refresh-project-insights" : "refresh-personal-insights");
    const content = document.getElementById(isProject ? "project-insights-content" : "personal-insights-content");
    button.disabled = true;
    button.textContent = "Working...";
    content.textContent = "Reviewing your spending...";
    try {
        const params = new URLSearchParams({ scope });
        if (project) params.set("project_id", String(project.id));
        const result = await request(`/ai/insights?${params}`);
        renderInsights(content, result);
    } catch (error) {
        content.textContent = error.message;
    } finally {
        button.disabled = false;
        button.textContent = "Generate";
    }
}

function renderInsights(content, result) {
    content.replaceChildren();
    (result.insights || []).forEach((insight) => {
        const article = document.createElement("article");
        const title = document.createElement("strong");
        title.textContent = insight.title;
        const detail = document.createElement("p");
        detail.textContent = insight.detail;
        const action = document.createElement("p");
        action.textContent = insight.action;
        article.append(title, detail, action);
        content.append(article);
    });
    (result.recommendations || []).forEach((recommendation) => {
        const article = document.createElement("article");
        const title = document.createElement("strong");
        title.textContent = `${recommendation.kind === "reading" ? "Read" : "Consider"}: ${recommendation.title}`;
        const detail = document.createElement("p");
        detail.textContent = recommendation.rationale;
        article.append(title, detail);
        content.append(article);
    });
    const summary = document.createElement("p");
    summary.className = "insights-project-summary";
    summary.textContent = result.project_summary;
    content.append(summary);
}

function resetProjectInsights() {
    const content = document.getElementById("project-insights-content");
    content.replaceChildren();
    const message = document.createElement("p");
    message.textContent = "Generate an AI overview of this project's spending.";
    content.append(message);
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
        state.role = selected?.role || null;
        applyRoleControls();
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
    state.role = activeProject()?.role || null;
    applyRoleControls();
    localStorage.setItem("activeProjectId", String(projectId));
    renderProjectNavigation();
    renderProjectPicker();
    setActiveView("projects");
    resetProjectInsights();
    loadReportData();
}

function activeProject() {
    return state.projects.find((project) => project.id === state.projectId);
}

function applyRoleControls() {
    const isOwner = state.role === "owner";
    document.querySelectorAll(".owner-only").forEach((control) => { control.hidden = !isOwner; });
    document.querySelectorAll(".project-create-control").forEach((control) => {
        control.hidden = location.hash === "#personal-spending" || (Boolean(state.projectId) && !isOwner);
    });
    document.getElementById("add-expense-button").hidden = !isOwner;
    elements.supplierWorkspace.hidden = !state.projects.some((project) => project.role === "supplier");
}

async function loadInvitations() {
    try {
        const invites = await request("/invites");
        renderInvitations(invites);
    } catch (error) {
        elements.invitationInbox.hidden = true;
        showToast(error.message);
    }
}

function renderInvitations(invites) {
    elements.invitationList.replaceChildren();
    elements.invitationInbox.hidden = !invites.length;
    invites.forEach((invite) => {
        const card = document.createElement("article");
        card.className = "invitation-card";
        const copy = document.createElement("div");
        copy.className = "invitation-card-copy";
        const title = document.createElement("strong");
        title.textContent = `${invite.project_name} · ${invite.role}`;
        const detail = document.createElement("span");
        detail.textContent = invite.expired
            ? "This invitation has expired. Ask the project owner to resend it."
            : invite.role === "supplier" ? `Assigned item: ${invite.item_name}` : "Read-only access to project expenses and reports.";
        copy.append(title, detail);
        const actions = document.createElement("div");
        actions.className = "invitation-code";
        const code = document.createElement("input");
        code.type = "text";
        code.inputMode = "numeric";
        code.pattern = "[0-9]{8}";
        code.maxLength = 8;
        code.autocomplete = "one-time-code";
        code.placeholder = "Email code";
        code.setAttribute("aria-label", `Code for ${invite.project_name}`);
        const accept = document.createElement("button");
        accept.type = "button";
        accept.className = "button button-primary";
        accept.dataset.action = "accept";
        accept.dataset.invitationId = String(invite.invitation_id);
        accept.textContent = "Accept";
        accept.disabled = Boolean(invite.expired);
        const decline = document.createElement("button");
        decline.type = "button";
        decline.className = "button button-light";
        decline.dataset.action = "decline";
        decline.dataset.invitationId = String(invite.invitation_id);
        decline.textContent = "Decline";
        if (!invite.expired) actions.append(code, accept);
        actions.append(decline);
        card.append(copy, actions);
        elements.invitationList.append(card);
    });
}

async function handleInvitationAction(event) {
    const button = event.target.closest("button[data-action]");
    if (!button) return;
    const invitationId = Number(button.dataset.invitationId);
    try {
        if (button.dataset.action === "accept") {
            const code = button.parentElement.querySelector("input").value.trim();
            if (!/^\d{8}$/.test(code)) return showToast("Enter the 8-digit code from your invitation email.");
            await request("/invite/accept", { method: "POST", body: { invitation_id: invitationId, code } });
            showToast("Invitation accepted.");
            await Promise.all([loadProjects(), loadInvitations(), loadSupplierItems()]);
        } else {
            await request("/invite/decline", { method: "POST", body: { invitation_id: invitationId } });
            showToast("Invitation declined.");
            await loadInvitations();
        }
    } catch (error) {
        showToast(error.message);
    }
}

async function loadSupplierItems() {
    try {
        state.supplierItems = await request("/supplier/items");
        renderSupplierItems();
    } catch {
        state.supplierItems = [];
        renderSupplierItems();
    }
}

function renderSupplierItems() {
    elements.supplierItemList.replaceChildren();
    elements.supplierWorkspace.hidden = state.supplierItems.length === 0;
    state.supplierItems.forEach((item, index) => {
        const card = document.createElement("article");
        card.className = "supplier-item-card";
        const heading = document.createElement("div");
        heading.className = "supplier-item-heading";
        const copy = document.createElement("div");
        copy.className = "supplier-item-heading";
        const name = document.createElement("strong");
        name.textContent = item.item_name;
        const project = document.createElement("span");
        project.textContent = item.project_name;
        copy.append(name, project);
        const review = document.createElement("span");
        review.className = `supplier-review ${item.latest_review?.status === "disputed" ? "review-disputed" : "review-accepted"}`;
        review.textContent = item.latest_review ? `Last response: ${item.latest_review.status}` : "Awaiting your review";
        heading.append(copy, review);

        const metrics = document.createElement("div");
        metrics.className = "supplier-item-metrics";
        [
            ["Recorded quantity", formatQuantity(item.quantity)],
            ["Total item cost", formatCurrencyFor(item.total_cost, item.currency)],
            ["Paid / remaining", `${formatCurrencyFor(item.total_paid, item.currency)} / ${formatCurrencyFor(item.remaining, item.currency)}`],
        ].forEach(([label, value]) => {
            const metric = document.createElement("span");
            metric.textContent = label;
            const amount = document.createElement("strong");
            amount.textContent = value;
            metric.append(amount);
            metrics.append(metric);
        });

        const actions = document.createElement("div");
        actions.className = "supplier-item-actions";
        [
            ["accepted", "Accept amounts", "button button-primary"],
            ["disputed", "Dispute amount", "button button-light"],
        ].forEach(([status, label, className]) => {
            const button = document.createElement("button");
            button.type = "button";
            button.className = className;
            button.dataset.reviewStatus = status;
            button.dataset.itemIndex = String(index);
            button.textContent = label;
            actions.append(button);
        });
        card.append(heading, metrics, actions);
        if (item.latest_review?.note) {
            const note = document.createElement("p");
            note.className = "supplier-review";
            note.textContent = `Supplier note: ${item.latest_review.note}`;
            card.append(note);
        }
        elements.supplierItemList.append(card);
    });
}

function formatCurrencyFor(amount, currencyCode) {
    const code = supportedCurrencies.has(currencyCode) ? currencyCode : "USD";
    return new Intl.NumberFormat(undefined, { style: "currency", currency: code }).format(Number(amount) || 0);
}

async function handleSupplierReview(event) {
    const button = event.target.closest("button[data-review-status]");
    if (!button) return;
    const item = state.supplierItems[Number(button.dataset.itemIndex)];
    if (!item) return;
    let note = "";
    if (button.dataset.reviewStatus === "disputed") {
        note = window.prompt("What amount or item detail is incorrect?")?.trim();
        if (!note) return;
    }
    try {
        await request("/supplier-reviews", {
            method: "POST",
            body: { project_id: item.project_id, item_name: item.item_name, status: button.dataset.reviewStatus, note: note || null },
        });
        showToast(button.dataset.reviewStatus === "disputed" ? "Dispute sent to the project owner." : "Amounts accepted.");
        await loadSupplierItems();
    } catch (error) {
        showToast(error.message);
    }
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
    elements.totalExpenses.textContent = formatCurrency(summary.total_expense);
    elements.totalPayments.textContent = formatCurrency(summary.total_payment);
    elements.balance.textContent = formatCurrency(summary.balance);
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
    renderBreakdown(report.category_breakdown || {});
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
    amount.textContent = formatCurrency((Number(expense.quantity) || 0) * (Number(expense.unit_price) || 0));
    row.append(main, amount);
    return row;
}

function renderBreakdown(categoryBreakdown) {
    elements.breakdown.replaceChildren();
    const entries = Object.entries(categoryBreakdown).sort((left, right) => right[1].total_cost - left[1].total_cost).slice(0, 5);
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
        amount.textContent = formatCurrency(Number(values.total_cost) || 0);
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
        const values = new FormData(form);
        const result = await request("/projects", { method: "POST", body: { name: values.get("name").trim(), currency: values.get("currency") } });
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
    const selectedCategory = String(values.get("category"));
    const category = selectedCategory === "Other" ? String(values.get("custom_category")).trim() : selectedCategory;
    if (!category) return showToast("Enter a name for the custom category.");
    const params = new URLSearchParams({ project_id: String(project.id), item_name: String(values.get("item_name")).trim(), quantity: String(values.get("quantity")), unit_price: String(values.get("unit_price")), category });
    submit.disabled = true;
    try {
        await request(`/expenses?${params}`, { method: "POST" });
        form.reset();
        toggleCustomCategory();
        document.getElementById("expense-dialog").close();
        showToast("Expense saved.");
        await loadReportData();
    } catch (error) {
        showToast(error.message);
    } finally {
        submit.disabled = false;
    }
}

function toggleCustomCategory() {
    const isOther = document.getElementById("expense-category").value === "Other";
    const group = document.getElementById("custom-category-group");
    const input = document.getElementById("custom-category");
    group.hidden = !isOther;
    input.required = isOther;
}

function toggleSupplierInviteItem() {
    const isSupplier = document.getElementById("invite-role").value === "supplier";
    const group = document.getElementById("supplier-invite-item-group");
    const select = document.getElementById("invite-item");
    group.hidden = !isSupplier;
    select.required = isSupplier;
}

function projectItemNames() {
    return [...new Set((state.report?.expenses || []).map((expense) => expense.item_name).filter(Boolean))].sort();
}

function fillItemOptions(select) {
    select.replaceChildren();
    projectItemNames().forEach((name) => select.add(new Option(name, name)));
}

async function openAccessDialog() {
    if (state.role !== "owner") return;
    fillItemOptions(document.getElementById("invite-item"));
    toggleSupplierInviteItem();
    document.getElementById("access-message").textContent = "";
    document.getElementById("access-dialog").showModal();
    await loadProjectAccess();
}

async function loadProjectAccess() {
    const project = activeProject();
    if (!project || state.role !== "owner") return;
    try {
        const [members, invites, reviews] = await Promise.all([
            request(`/projects/${project.id}/members`),
            request(`/projects/${project.id}/invites`),
            request(`/projects/${project.id}/supplier-reviews`),
        ]);
        renderAccessList("project-member-list", members.map((member) => ({
            primary: `${member.name} · ${member.email}`,
            detail: member.role === "supplier" ? `Supplier · ${member.item_name}` : member.role === "viewer" ? "Viewer · read-only" : "Owner",
        })));
        renderAccessList("pending-invite-list", invites.map((invite) => ({
            primary: invite.email,
            detail: invite.role === "supplier" ? `Pending supplier · ${invite.item_name}` : "Pending viewer · read-only",
        })));
        renderAccessList("supplier-review-list", reviews.map((review) => ({
            primary: `${review.status === "disputed" ? "DISPUTE" : "Accepted"} · ${review.item_name}`,
            detail: `${review.email}${review.note ? ` · ${review.note}` : ""} · ${formatDate(review.created_at)}`,
            status: review.status,
        })));
    } catch (error) {
        showAccessMessage(error.message, false);
    }
}

function renderAccessList(id, rows) {
    const list = document.getElementById(id);
    list.replaceChildren();
    if (!rows.length) {
        const empty = document.createElement("p");
        empty.className = "access-list-empty";
        empty.textContent = "Nothing here yet.";
        list.append(empty);
        return;
    }
    rows.forEach((row) => {
        const line = document.createElement("div");
        line.className = "access-list-row";
        const primary = document.createElement("strong");
        primary.textContent = row.primary;
        if (row.status) primary.classList.add(row.status === "disputed" ? "review-disputed" : "review-accepted");
        const detail = document.createElement("span");
        detail.textContent = row.detail;
        line.append(primary, detail);
        list.append(line);
    });
}

function showAccessMessage(message, success) {
    const element = document.getElementById("access-message");
    element.textContent = message;
    element.className = `form-context ${success ? "access-message-success" : "access-message-error"}`;
}

async function sendInvitation(event) {
    event.preventDefault();
    const form = event.currentTarget;
    const project = activeProject();
    if (!project || state.role !== "owner") return;
    const values = new FormData(form);
    const body = { email: String(values.get("email")).trim(), role: String(values.get("role")), project_id: project.id };
    if (body.role === "supplier") body.item_name = String(values.get("item_name") || "");
    try {
        await request("/invite", { method: "POST", body });
        form.reset();
        toggleSupplierInviteItem();
        showAccessMessage("Invitation emailed with a one-time acceptance code.", true);
        await loadProjectAccess();
    } catch (error) {
        showAccessMessage(error.message, false);
    }
}

function openPaymentDialog() {
    if (state.role !== "owner") return;
    fillItemOptions(document.getElementById("payment-item"));
    if (!projectItemNames().length) return showToast("Record an expense item before recording a payment.");
    document.getElementById("payment-dialog").showModal();
}

async function savePayment(event) {
    event.preventDefault();
    const form = event.currentTarget;
    const project = activeProject();
    if (!project || state.role !== "owner") return;
    const values = new FormData(form);
    const params = new URLSearchParams({
        project_id: String(project.id),
        item_name: String(values.get("item_name")),
        amount: String(values.get("amount")),
        method: String(values.get("method")).trim(),
    });
    const submit = form.querySelector('[type="submit"]');
    submit.disabled = true;
    try {
        await request(`/payments?${params}`, { method: "POST" });
        form.reset();
        document.getElementById("payment-dialog").close();
        showToast("Payment recorded.");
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
    document.getElementById("report-period").value = "monthly";
    document.getElementById("report-category").value = "";
    document.getElementById("report-item").value = "";
    document.getElementById("report-view").value = "categories";
    document.getElementById("report-dialog").showModal();
    await refreshReport();
}

function reportQuery() {
    const params = new URLSearchParams({ period: document.getElementById("report-period").value });
    const category = document.getElementById("report-category").value;
    const item = document.getElementById("report-item").value.trim();
    if (category) params.set("category", category);
    if (item) params.set("item", item);
    return params.toString();
}

async function refreshReport() {
    const project = activeProject();
    if (!project) return;
    const requestId = ++state.reportRequestId;
    elements.reportContent.textContent = "Loading report...";
    try {
        const report = await request(`/reports/project/${project.id}?${reportQuery()}`);
        if (report.error) throw new Error(report.error);
        if (requestId !== state.reportRequestId) return;
        updateReportCategories(report.available_categories || []);
        state.report = report;
        renderReport(report);
    } catch (error) {
        if (requestId !== state.reportRequestId) return;
        elements.reportContent.textContent = error.message;
    }
}

function updateReportCategories(categories) {
    const select = document.getElementById("report-category");
    const selected = select.value;
    select.replaceChildren(new Option("All categories", ""));
    categories.forEach((category) => select.add(new Option(category, category)));
    if (categories.includes(selected)) select.value = selected;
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
        amount.textContent = formatCurrency(Number(value) || 0);
        metric.append(name, amount);
        metrics.append(metric);
    });
    elements.reportContent.append(metrics);
    if (document.getElementById("report-view").value === "items") {
        const itemRows = [];
        Object.entries(report.category_breakdown || {}).forEach(([category, values]) => {
            Object.entries(values.items || {}).forEach(([name, item]) => {
                itemRows.push([`${name} · ${category} · Qty ${formatQuantity(item.quantity)}`, formatCurrency(item.total_cost)]);
            });
        });
        appendReportLines("Items", itemRows);
    } else {
        renderReportCategories(report.category_breakdown || {});
    }
    appendReportLines("Payments", (report.payments || []).map((payment) => [payment.method || "Payment", formatCurrency(Number(payment.amount) || 0)]));
}

function renderReportCategories(categories) {
    const entries = Object.entries(categories).sort((left, right) => right[1].total_cost - left[1].total_cost);
    const heading = document.createElement("h3");
    heading.className = "report-subheading";
    heading.textContent = "Expenses by category";
    elements.reportContent.append(heading);
    if (!entries.length) {
        const empty = document.createElement("p");
        empty.className = "report-empty";
        empty.textContent = "No expenses match these filters.";
        elements.reportContent.append(empty);
        return;
    }
    entries.forEach(([category, values]) => {
        const section = document.createElement("section");
        section.className = "report-category";
        const title = document.createElement("div");
        title.className = "report-category-heading";
        const name = document.createElement("span");
        name.textContent = category;
        const amount = document.createElement("strong");
        amount.textContent = formatCurrency(values.total_cost);
        title.append(name, amount);
        section.append(title);
        Object.entries(values.items || {}).sort((left, right) => right[1].total_cost - left[1].total_cost).forEach(([item, itemValues]) => {
            const line = document.createElement("div");
            line.className = "report-line report-item-line";
            const itemName = document.createElement("span");
            itemName.textContent = `${item} · Qty ${formatQuantity(itemValues.quantity)}`;
            const itemAmount = document.createElement("strong");
            itemAmount.textContent = formatCurrency(itemValues.total_cost);
            line.append(itemName, itemAmount);
            section.append(line);
        });
        elements.reportContent.append(section);
    });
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

function formatQuantity(value) {
    return new Intl.NumberFormat(undefined, { maximumFractionDigits: 2 }).format(Number(value) || 0);
}

async function downloadPdf() {
    const project = activeProject();
    if (!project) return showToast("Create a project to download its report.");
    setStatus("Preparing PDF...");
    try {
        const response = await fetch(`${API_BASE}/pdf/project/${project.id}?${reportQuery()}`, { headers: { Authorization: `Bearer ${token}` } });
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