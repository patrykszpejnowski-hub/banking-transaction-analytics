library(DBI)
library(RPostgres)
library(tidyverse)
library(rstatix)
library(broom)
library(corrplot)
library(getPass)
library(coin)

# Locate the project root from the script location or working directory.
find_project_root <- function() {
  args <- commandArgs(trailingOnly = FALSE)
  script_arg <- grep("^--file=", args, value = TRUE)
  candidates <- character()

  if (length(script_arg) > 0L) {
    candidates <- c(candidates, dirname(sub("^--file=", "", script_arg[1])))
  }

  # Support Source in RStudio and source() from another working directory.
  for (frame in rev(sys.frames())) {
    if (is.character(frame$ofile) && length(frame$ofile) == 1L) {
      candidates <- c(candidates, dirname(frame$ofile))
    }
  }

  if (requireNamespace("rstudioapi", quietly = TRUE) &&
      rstudioapi::isAvailable()) {
    editor_path <- tryCatch(
      rstudioapi::getSourceEditorContext()$path,
      error = function(e) ""
    )
    if (nzchar(editor_path)) {
      candidates <- c(candidates, dirname(editor_path))
    }
  }

  candidates <- c(candidates, getwd())

  for (candidate in candidates) {
    current <- normalizePath(candidate, winslash = "/", mustWork = FALSE)
    repeat {
      if (file.exists(file.path(current, "database", "schema.sql")) &&
          file.exists(file.path(current, "r", "statistical_analysis.R"))) {
        return(current)
      }
      parent <- dirname(current)
      if (identical(parent, current)) break
      current <- parent
    }
  }

  stop("Project root not found. Open the project in RStudio or run its R script.")
}

project_root <- find_project_root()

# Read the shared database configuration (KEY=VALUE format).
env_file <- file.path(project_root, ".env")
if (file.exists(env_file)) {
  readRenviron(env_file)
}

db_port <- suppressWarnings(as.integer(Sys.getenv("DB_PORT", "5432")))
if (is.na(db_port) || db_port < 1L || db_port > 65535L) {
  stop("DB_PORT must be an integer between 1 and 65535.")
}

# Load data from PostgreSQL
load_data <- function() {
  
  password <- getPass("Enter PostgreSQL password: ")
  
  con <- dbConnect(
    RPostgres::Postgres(),
    dbname = Sys.getenv("DB_NAME", "banking_analytics"),
    host = Sys.getenv("DB_HOST", "localhost"),
    port = db_port,
    user = Sys.getenv("DB_USER", "postgres"),
    password = password
  )
  
  on.exit(dbDisconnect(con), add = TRUE)
  
  df <- dbGetQuery(
    con,
    "SELECT * FROM transaction_details ORDER BY transaction_id"
  )
  
  return(df)
}

# Load dataset
df <- load_data()

cat("Connection successful!\n")
cat("Rows:", nrow(df), "\n")
cat("Columns:", ncol(df), "\n")

head(df)

# Output directories
charts_dir <- file.path(project_root, "outputs", "r_charts")
reports_dir <- file.path(project_root, "outputs", "r_reports")

dir.create(charts_dir, recursive = TRUE, showWarnings = FALSE)
dir.create(reports_dir, recursive = TRUE, showWarnings = FALSE)

# Visualization settings
theme_set(theme_minimal(base_size = 13))

# Significance level
alpha <- 0.05

set.seed(42)

# Data preparation
df <- df %>%
  mutate(
    transaction_date = as.POSIXct(transaction_date),
    birth_date = as.Date(birth_date),
    opening_date = as.Date(opening_date),
    registration_date = as.Date(registration_date),
    
    payment_method = as.factor(payment_method),
    account_type = as.factor(account_type),
    transaction_status = as.factor(transaction_status),
    gender = as.factor(gender),
    direction = as.factor(direction),
    
    age_group = cut(
      customer_age,
      breaks = c(18, 30, 45, 60, Inf),
      labels = c("18-29", "30-44", "45-59", "60+"),
      right = FALSE
    )
  )

# Select completed transactions
completed <- df %>%
  filter(transaction_status == "Completed")

cat("\n--- DATA PREPARATION ---\n")
cat("Total transactions:", nrow(df), "\n")
cat("Completed transactions:", nrow(completed), "\n")

str(completed)

# Descriptive statistics by payment method
descriptive_stats <- completed %>%
  group_by(payment_method) %>%
  summarise(
    transaction_count = n(),
    total_amount = sum(amount),
    mean_amount = mean(amount),
    median_amount = median(amount),
    standard_deviation = sd(amount),
    variance = var(amount),
    minimum = min(amount),
    q1 = quantile(amount, 0.25),
    q3 = quantile(amount, 0.75),
    maximum = max(amount),
    iqr = IQR(amount),
    coefficient_of_variation = sd(amount) / mean(amount) * 100,
    .groups = "drop"
  )

cat("\n--- DESCRIPTIVE STATISTICS ---\n")

print(descriptive_stats, width = Inf)

write_csv(
  descriptive_stats,
  file.path(reports_dir, "descriptive_statistics.csv")
)

# Shapiro-Wilk normality test
set.seed(42)

amount_sample <- sample(
  completed$amount,
  size = min(5000, nrow(completed))
)

shapiro_original <- shapiro.test(amount_sample)

shapiro_log <- shapiro.test(
  log10(amount_sample)
)

cat("\n--- SHAPIRO-WILK TEST ---\n")

cat("\nOriginal amounts:\n")
print(shapiro_original)

cat("\nLog-transformed amounts:\n")
print(shapiro_log)

# Q-Q plot - original amounts
p1 <- ggplot(
  data.frame(amount = amount_sample),
  aes(sample = amount)
) +
  stat_qq() +
  stat_qq_line(color = "red") +
  labs(
    title = "Q-Q Plot - Transaction Amounts",
    x = "Theoretical Quantiles",
    y = "Sample Quantiles"
  )

ggsave(
  file.path(charts_dir, "01_qq_original.png"),
  plot = p1,
  width = 10,
  height = 6,
  dpi = 300
)

# Q-Q plot - log-transformed amounts
p2 <- ggplot(
  data.frame(log_amount = log10(amount_sample)),
  aes(sample = log_amount)
) +
  stat_qq() +
  stat_qq_line(color = "red") +
  labs(
    title = "Q-Q Plot - Log-Transformed Amounts",
    x = "Theoretical Quantiles",
    y = "Sample Quantiles"
  )

ggsave(
  file.path(charts_dir, "02_qq_log.png"),
  plot = p2,
  width = 10,
  height = 6,
  dpi = 300
)

# Export normality test results
normality_results <- bind_rows(
  tidy(shapiro_original) %>%
    mutate(distribution = "Original"),
  
  tidy(shapiro_log) %>%
    mutate(distribution = "Log-transformed")
)

write_csv(
  normality_results,
  file.path(reports_dir, "normality_tests.csv")
)

# Chi-square test of independence

set.seed(42)

customer_sample <- completed %>%
  arrange(transaction_id) %>%
  group_by(customer_id) %>%
  slice_sample(n = 1) %>%
  ungroup()

contingency_table <- table(
  customer_sample$age_group,
  customer_sample$payment_method
)

cat("\n--- CONTINGENCY TABLE ---\n")
print(contingency_table)

cat("\n--- PAYMENT METHOD SHARE (%) ---\n")

print(
  round(
    prop.table(contingency_table, margin = 1) * 100,
    2
  )
)

# Chi-square test
chi_square <- chisq.test(contingency_table)

cat("\n--- CHI-SQUARE TEST ---\n")
print(chi_square)

# Check expected frequencies
cat("\n--- EXPECTED FREQUENCIES ---\n")
print(round(chi_square$expected, 2))

cat(
  "\nMinimum expected frequency:",
  min(chi_square$expected),
  "\n"
)

# Statistical decision
if (chi_square$p.value < alpha) {
  cat("Decision: Reject H0\n")
  cat("Age group and payment method are associated.\n")
} else {
  cat("Decision: Fail to reject H0\n")
}

# Cramer's V effect size

cramers_v <- sqrt(
  as.numeric(chi_square$statistic) /
    (
      sum(contingency_table) *
        min(
          nrow(contingency_table) - 1,
          ncol(contingency_table) - 1
        )
    )
)

cat("\n--- CRAMER'S V ---\n")
cat("Cramer's V:", round(cramers_v, 4), "\n")

# Standardized residuals

residuals_df <- as.data.frame(
  as.table(chi_square$stdres)
)

colnames(residuals_df) <- c(
  "age_group",
  "payment_method",
  "residual"
)

p3 <- ggplot(
  residuals_df,
  aes(
    x = payment_method,
    y = age_group,
    fill = residual
  )
) +
  geom_tile(color = "white") +
  geom_text(
    aes(label = round(residual, 2))
  ) +
  scale_fill_gradient2(
    low = "steelblue",
    mid = "white",
    high = "firebrick",
    midpoint = 0
  ) +
  labs(
    title = "Age Group and Payment Method Association",
    subtitle = "Standardized Chi-Square Residuals",
    x = "Payment Method",
    y = "Age Group",
    fill = "Residual"
  )

ggsave(
  file.path(charts_dir, "03_chi_square_residuals.png"),
  plot = p3,
  width = 10,
  height = 6,
  dpi = 300
)

# Export chi-square results

chi_square_results <- tidy(chi_square) %>%
  mutate(
    cramers_v = cramers_v,
    sample_size = sum(contingency_table),
    min_expected = min(chi_square$expected),
    significant = p.value < alpha
  )

write_csv(
  chi_square_results,
  file.path(reports_dir, "chi_square_results.csv")
)

write_csv(
  residuals_df,
  file.path(reports_dir, "chi_square_residuals.csv")
)

# Kruskal-Wallis test

kruskal_result <- kruskal.test(
  amount ~ payment_method,
  data = customer_sample
)

cat("\n--- KRUSKAL-WALLIS TEST ---\n")

print(kruskal_result)

if (kruskal_result$p.value < alpha) {
  cat("Decision: Reject H0\n")
  cat("Transaction amount distributions differ between payment methods.\n")
} else {
  cat("Decision: Fail to reject H0\n")
  
}

# Transaction amounts by payment method

p4 <- ggplot(
  customer_sample,
  aes(
    x = payment_method,
    y = amount,
    fill = payment_method
  )
) +
  geom_boxplot(alpha = 0.75) +
  scale_y_log10() +
  scale_fill_brewer(palette = "Set2") +
  labs(
    title = "Transaction Amounts by Payment Method",
    subtitle = "One transaction per customer - logarithmic scale",
    x = "Payment Method",
    y = "Transaction Amount (PLN)"
  ) +
  theme(legend.position = "none")

ggsave(
  file.path(charts_dir, "04_payment_method_boxplot.png"),
  plot = p4,
  width = 10,
  height = 6,
  dpi = 300
)

# Export Kruskal-Wallis results

kruskal_results <- tidy(kruskal_result) %>%
  mutate(
    significant = p.value < alpha,
    sample_size = nrow(customer_sample)
  )

# Kruskal-Wallis effect size
kruskal_effect <- rstatix::kruskal_effsize(
  customer_sample,
  amount ~ payment_method
)

cat("\n--- KRUSKAL-WALLIS EFFECT SIZE ---\n")

print(kruskal_effect)

write_csv(
  kruskal_results,
  file.path(reports_dir, "kruskal_wallis_results.csv")
)

write_csv(
  kruskal_effect,
  file.path(reports_dir, "kruskal_wallis_effect.csv")
)

# Dunn's post-hoc test

if (kruskal_result$p.value < alpha) {
  
  dunn_results <- customer_sample %>%
    dunn_test(
      amount ~ payment_method,
      p.adjust.method = "holm"
    )
  
  cat("\n--- DUNN POST-HOC TEST ---\n")
  
  print(dunn_results, width = Inf)
  
  write_csv(
    dunn_results,
    file.path(reports_dir, "dunn_test_results.csv")
  )
}

# Customer-level spending analysis

customer_spending <- completed %>%
  filter(
    direction == "Outgoing",
    payment_method %in% c("Card", "BLIK")
  ) %>%
  group_by(customer_id, gender) %>%
  summarise(
    median_amount = median(amount),
    transaction_count = n(),
    .groups = "drop"
  )

gender_summary <- customer_spending %>%
  group_by(gender) %>%
  summarise(
    customer_count = n(),
    mean_payment = mean(median_amount),
    median_payment = median(median_amount),
    standard_deviation = sd(median_amount),
    .groups = "drop"
  )

cat("\n--- CUSTOMER SPENDING BY GENDER ---\n")

print(gender_summary)

# Mann-Whitney U test

mann_whitney_result <- wilcox.test(
  median_amount ~ gender,
  data = customer_spending,
  exact = FALSE
)

cat("\n--- MANN-WHITNEY U TEST ---\n")

print(mann_whitney_result)

if (mann_whitney_result$p.value < alpha) {
  cat("Decision: Reject H0\n")
} else {
  cat("Decision: Fail to reject H0\n")
}

# Mann-Whitney effect size

mann_whitney_effect <- rstatix::wilcox_effsize(
  customer_spending,
  median_amount ~ gender
)

cat("\n--- MANN-WHITNEY EFFECT SIZE ---\n")

print(mann_whitney_effect)

# Customer spending by gender

p5 <- ggplot(
  customer_spending,
  aes(
    x = gender,
    y = median_amount,
    fill = gender
  )
) +
  geom_violin(trim = FALSE, alpha = 0.6) +
  geom_boxplot(width = 0.15, alpha = 0.8) +
  scale_y_log10() +
  scale_fill_brewer(palette = "Set2") +
  labs(
    title = "Customer Spending by Gender",
    subtitle = "Median card and BLIK payment per customer",
    x = "Gender",
    y = "Median Payment Amount (PLN)"
  ) +
  theme(legend.position = "none")

ggsave(
  file.path(charts_dir, "05_spending_by_gender.png"),
  plot = p5,
  width = 10,
  height = 6,
  dpi = 300
)

# Export Mann-Whitney results

mann_whitney_results <- tidy(mann_whitney_result) %>%
  mutate(
    significant = p.value < alpha,
    sample_size = nrow(customer_spending)
  )

write_csv(
  mann_whitney_results,
  file.path(reports_dir, "mann_whitney_results.csv")
)

write_csv(
  mann_whitney_effect,
  file.path(reports_dir, "mann_whitney_effect.csv")
)

write_csv(
  gender_summary,
  file.path(reports_dir, "gender_spending_summary.csv")
)

# Multiple linear regression - data preparation

reference_date <- as.Date("2026-11-27")

regression_data <- completed %>%
  group_by(customer_id) %>%
  summarise(
    gender = first(gender),
    birth_date = first(birth_date),
    registration_date = first(registration_date),
    account_count = n_distinct(account_number),
    transaction_count = n(),
    avg_amount = mean(amount),
    .groups = "drop"
  ) %>%
  mutate(
    customer_age = lubridate::time_length(
      lubridate::interval(birth_date, reference_date),
      "years"
    ),
    customer_tenure = as.numeric(
      reference_date - registration_date
    ) / 365.25,
    log_avg_amount = log(avg_amount),
    log_transaction_count = log(transaction_count)
  )

cat("\n--- REGRESSION DATA ---\n")

print(head(regression_data))

cat("Customers:", nrow(regression_data), "\n")

# Multiple linear regression model

regression_model <- lm(
  log_avg_amount ~
    customer_age +
    gender +
    account_count +
    log_transaction_count +
    customer_tenure,
  data = regression_data
)

cat("\n--- MULTIPLE LINEAR REGRESSION ---\n")

print(summary(regression_model))

# Regression coefficients

regression_coefficients <- broom::tidy(
  regression_model,
  conf.int = TRUE
) %>%
  mutate(
    significant = p.value < alpha,
    percentage_change = case_when(
      term == "(Intercept)" ~ NA_real_,
      term == "log_transaction_count" ~ (1.01^estimate - 1) * 100,
      TRUE ~ (exp(estimate) - 1) * 100
    ),
    interpretation = case_when(
      term == "(Intercept)" ~ "Baseline",
      term == "log_transaction_count" ~ "Per 1% increase in transaction count",
      term == "customer_age" ~ "Per additional year of age",
      term == "customer_tenure" ~ "Per additional year of tenure",
      term == "account_count" ~ "Per additional observed account",
      TRUE ~ "Relative to reference category"
    )
  )

cat("\n--- REGRESSION COEFFICIENTS ---\n")

print(regression_coefficients, width = Inf)

write_csv(
  regression_coefficients,
  file.path(reports_dir, "regression_coefficients.csv")
)

# Model performance statistics

model_metrics <- broom::glance(regression_model)

cat("\n--- MODEL PERFORMANCE ---\n")

print(model_metrics, width = Inf)

write_csv(
  model_metrics,
  file.path(reports_dir, "regression_model_metrics.csv")
)

# Heteroskedasticity-consistent standard errors

robust_model <- lmtest::coeftest(
  regression_model,
  vcov. = sandwich::vcovHC(
    regression_model,
    type = "HC3"
  )
)

cat("\n--- ROBUST REGRESSION COEFFICIENTS ---\n")

print(robust_model)

critical_value <- qt(1 - alpha / 2, df = df.residual(regression_model))

robust_results <- broom::tidy(robust_model) %>%
  mutate(
    conf.low = estimate - critical_value * std.error,
    conf.high = estimate + critical_value * std.error,
    significant = p.value < alpha
  )

write_csv(
  robust_results,
  file.path(reports_dir, "regression_robust_coefficients.csv")
)

# Regression coefficient plot

p6 <- robust_results %>%
  filter(term != "(Intercept)") %>%
  ggplot(
    aes(
      x = estimate,
      y = reorder(term, estimate),
      color = significant
    )
  ) +
  geom_vline(
    xintercept = 0,
    linetype = "dashed"
  ) +
  geom_errorbar(
    aes(
      xmin = conf.low,
      xmax = conf.high
    ),
    width = 0.2,
    orientation = "y"
  ) +
  geom_point(size = 3) +
  scale_color_manual(
    values = c(
      "TRUE" = "steelblue",
      "FALSE" = "gray60"
    )
  ) +
  labs(
    title = "Multiple Linear Regression Coefficients",
    subtitle = "Estimates with HC3 robust 95% confidence intervals",
    x = "Coefficient Estimate",
    y = "Predictor",
    color = "Significant"
  )

ggsave(
  file.path(charts_dir, "06_regression_coefficients.png"),
  plot = p6,
  width = 10,
  height = 6,
  dpi = 300
)
# Regression diagnostic plots

png(
  file.path(charts_dir, "07_regression_diagnostics.png"),
  width = 3600,
  height = 2700,
  res = 300
)

par(mfrow = c(2, 2))

plot(regression_model, which = c(1, 2, 3, 5))

dev.off()

par(mfrow = c(1, 1))

# Residual normality test

model_residuals <- residuals(regression_model)

residual_normality <- shapiro.test(model_residuals)

cat("\n--- RESIDUAL NORMALITY TEST ---\n")

print(residual_normality)

# Breusch-Pagan heteroskedasticity test

bp_test <- lmtest::bptest(regression_model)

cat("\n--- BREUSCH-PAGAN TEST ---\n")

print(bp_test)

# Variance Inflation Factor

vif_values <- car::vif(regression_model)

vif_results <- tibble(
  variable = names(vif_values),
  vif = as.numeric(vif_values)
)

cat("\n--- MULTICOLLINEARITY - VIF ---\n")

print(vif_results)

write_csv(
  vif_results,
  file.path(reports_dir, "regression_vif.csv")
)

# Cook's distance

cooks_values <- cooks.distance(regression_model)

cooks_threshold <- 4 / nobs(regression_model)

influence_results <- regression_data %>%
  mutate(
    cooks_distance = as.numeric(cooks_values),
    standardized_residual = rstandard(regression_model),
    influential = cooks_distance > cooks_threshold
  )

influential_customers <- influence_results %>%
  filter(influential) %>%
  arrange(desc(cooks_distance))

cat("\n--- COOK'S DISTANCE ---\n")

cat("Threshold:", cooks_threshold, "\n")

cat(
  "Potentially influential observations:",
  nrow(influential_customers),
  "\n"
)

print(head(influential_customers, 10))

write_csv(
  influential_customers,
  file.path(reports_dir, "influential_customers.csv")
)

# Cook's distance visualization

p7 <- ggplot(
  influence_results,
  aes(
    x = customer_id,
    y = cooks_distance,
    color = influential
  )
) +
  geom_point(alpha = 0.7) +
  geom_hline(
    yintercept = cooks_threshold,
    linetype = "dashed",
    color = "red"
  ) +
  scale_color_manual(
    values = c(
      "TRUE" = "firebrick",
      "FALSE" = "steelblue"
    )
  ) +
  labs(
    title = "Cook's Distance by Customer",
    subtitle = "Potentially influential observations",
    x = "Customer ID",
    y = "Cook's Distance",
    color = "Influential"
  )

ggsave(
  file.path(charts_dir, "08_cooks_distance.png"),
  plot = p7,
  width = 12,
  height = 6,
  dpi = 300
)

# Export regression diagnostic results

diagnostic_results <- bind_rows(
  broom::tidy(residual_normality) %>%
    mutate(test = "Shapiro-Wilk"),
  broom::tidy(bp_test) %>%
    mutate(test = "Breusch-Pagan")
) %>%
  mutate(
    reject_null = p.value < alpha
  )

write_csv(
  diagnostic_results,
  file.path(reports_dir, "regression_diagnostic_tests.csv")
)

cat("\nRegression diagnostics completed successfully!\n")

# Final statistical summary

statistical_summary <- tibble(
  test = c(
    "Shapiro-Wilk - Original amounts",
    "Shapiro-Wilk - Log amounts",
    "Chi-square",
    "Kruskal-Wallis",
    "Mann-Whitney U",
    "Shapiro-Wilk - Regression residuals",
    "Breusch-Pagan"
  ),
  statistic = c(
    unname(shapiro_original$statistic),
    unname(shapiro_log$statistic),
    unname(chi_square$statistic),
    unname(kruskal_result$statistic),
    unname(mann_whitney_result$statistic),
    unname(residual_normality$statistic),
    unname(bp_test$statistic)
  ),
  p_value = c(
    shapiro_original$p.value,
    shapiro_log$p.value,
    chi_square$p.value,
    kruskal_result$p.value,
    mann_whitney_result$p.value,
    residual_normality$p.value,
    bp_test$p.value
  )
) %>%
  mutate(
    alpha = 0.05,
    decision = if_else(
      p_value < alpha,
      "Reject H0",
      "Fail to reject H0"
    )
  )

cat("\n--- FINAL STATISTICAL SUMMARY ---\n")

print(statistical_summary, width = Inf)

write_csv(
  statistical_summary,
  file.path(reports_dir, "statistical_summary.csv")
)

# Final regression summary

regression_summary <- tibble(
  metric = c(
    "Observations",
    "Predictors",
    "R-squared",
    "Adjusted R-squared",
    "Residual standard error",
    "Maximum VIF",
    "Influential observations",
    "Influential observations (%)",
    "Significant predictors (HC3)"
  ),
  value = c(
    nobs(regression_model),
    length(coef(regression_model)) - 1,
    summary(regression_model)$r.squared,
    summary(regression_model)$adj.r.squared,
    sigma(regression_model),
    max(vif_values),
    nrow(influential_customers),
    nrow(influential_customers) /
      nobs(regression_model) * 100,
    sum(
      robust_results$p.value < alpha &
        robust_results$term != "(Intercept)"
    )
  )
)

print(regression_summary)

write_csv(
  regression_summary,
  file.path(reports_dir, "regression_summary.csv")
)

# Reproducibility - session information

capture.output(
  sessionInfo(),
  file = file.path(reports_dir, "session_info.txt")
)

cat("\n========================================\n")
cat("STATISTICAL ANALYSIS COMPLETED\n")
cat("========================================\n")

cat(
  "Transactions analyzed:",
  nrow(completed),
  "\n"
)

cat(
  "Customers analyzed:",
  nrow(regression_data),
  "\n"
)

cat("All statistical reports saved.\n")