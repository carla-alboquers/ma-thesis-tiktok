#' 20_models.R
#'
#' Models of the MSc thesis (Chapter 3, section 3.5):
#' TikTok usage intensity, share watched and engagement with branded content
#'
#' Input:  data_clean/analysis_views.csv (written by notebook 15)
#' Output: one CSV table per model and two PNG plots in output/

# --- Load libraries --- #
library(sandwich)   # clustered standard errors (vcovCL)
library(lmtest)     # tests with these standard errors (coeftest, coefci) and the likelihood ratio test (lrtest)
library(car)        # variance inflation factors (vif)

# --- Load and Inspect Data --- #
# read the analysis file (one row per view); keep video_id as text
views <- read.csv("data_clean/analysis_views.csv",
                  colClasses = c(video_id = "character")
                  )
# show the first rows
print(head(views, n = 5))

# --- Samples --- #
# main sample: the views of the 10 donors (donors 2 and 4 are left out)
main_data <- views[views$main_sample == 1, ]
# Model 2 sample: the branded views of these donors from their oldest like onwards
model2_data <- views[views$model2_sample == 1, ]

# size of the full file
cat("All views:", nrow(views),
    "| donors:", length(unique(views$donor_id)),
    "| donor-weeks:", length(unique(views$donor_week)), "\n")
# size of the main sample
cat("Main sample:", nrow(main_data),
    "| donors:", length(unique(main_data$donor_id)),
    "| donor-weeks:", length(unique(main_data$donor_week)), "\n")
# size of the Model 2 sample
cat("Model 2 sample:", nrow(model2_data),
    "| donors:", length(unique(model2_data$donor_id)),
    "| donor-weeks:", length(unique(model2_data$donor_week)), "\n")
# number of engaged views in the Model 2 sample
cat("Engaged:", sum(model2_data$engaged),
    "| engaged with shares:", sum(model2_data$engaged_with_shares),
    "| mean of engaged:", mean(model2_data$engaged), "\n")

# --- Function for the Result Tables --- #
# makes one clean table from a model and its clustered variance matrix
make_table <- function(model, clustered_vcov) {
    # coefficients, clustered standard errors, test statistics and p-values
    tests <- coeftest(model, vcov = clustered_vcov)
    # 95% confidence intervals with the same standard errors
    intervals <- coefci(model, vcov = clustered_vcov, level = 0.95)
    # put the columns we report into one table
    results <- data.frame(term        = rownames(tests),
                          coefficient = tests[, 1],
                          std_error   = tests[, 2],
                          p_value     = tests[, 4],
                          ci_low      = intervals[, 1],
                          ci_high     = intervals[, 2]
                          )
    # leave the donor and month dummies out of the table
    results <- results[!grepl("factor", results$term), ]
    # two rows that state that the dummies are in the model
    dummies <- data.frame(term        = c("donor dummies: included", "month dummies: included"),
                          coefficient = NA,
                          std_error   = NA,
                          p_value     = NA,
                          ci_low      = NA,
                          ci_high     = NA
                          )
    # add these two rows at the bottom
    results <- rbind(results, dummies)
    # number the rows 1, 2, 3, ...
    rownames(results) <- NULL
    # give the table back
    return(results)
}

# --- Model 1 (H1): Share Watched --- #
# share_watched_i = beta_0 + beta_1 * prev_minutes_per_day_i + beta_2 * log_video_length_i
#                   + beta_3 * log_position_i + donor dummies + month dummies + e_i
model1 <- lm(share_watched ~ prev_minutes_per_day + log_video_length + log_position +
                 factor(donor_id) + factor(month),
             data = main_data)
# variance matrix of the coefficients, clustered by donor-week
model1_vcov <- vcovCL(model1, cluster = ~ donor_week)
# all coefficients with clustered standard errors
print(coeftest(model1, vcov = model1_vcov))
# clean table without the dummies
table_model1 <- make_table(model1, model1_vcov)
print(table_model1)
# save the table
write.csv(table_model1, "output/table_model1.csv", row.names = FALSE, na = "")
cat("Saved output/table_model1.csv\n")

# --- Model 2 (H2, H3): Engagement with Branded Content --- #
# log odds of engaged_i = beta_0 + beta_1 * share_watched_i + beta_2 * prev_minutes_per_day_i
#                         + beta_3 * log_video_length_i + beta_4 * log_position_i
#                         + donor dummies + month dummies
model2 <- glm(engaged ~ share_watched + prev_minutes_per_day + log_video_length + log_position +
                  factor(donor_id) + factor(month),
              family = binomial,
              data = model2_data)
# TRUE if the estimation found a solution
cat("Model 2 converged:", model2$converged, "\n")
# variance matrix of the coefficients, clustered by donor-week
model2_vcov <- vcovCL(model2, cluster = ~ donor_week)
# all coefficients with clustered standard errors
print(coeftest(model2, vcov = model2_vcov))
# clean table without the dummies
table_model2 <- make_table(model2, model2_vcov)
# odds ratio = e to the power of the coefficient
table_model2$odds_ratio <- exp(table_model2$coefficient)
print(table_model2)
# save the table
write.csv(table_model2, "output/table_model2.csv", row.names = FALSE, na = "")
cat("Saved output/table_model2.csv\n")

# --- H4: Share Watched between Usage and Engagement --- #
# Model 1 again, now on the Model 2 sample (the same views as Model 2)
model1_h4 <- lm(share_watched ~ prev_minutes_per_day + log_video_length + log_position +
                    factor(donor_id) + factor(month),
                data = model2_data)
# variance matrix of the coefficients, clustered by donor-week
model1_h4_vcov <- vcovCL(model1_h4, cluster = ~ donor_week)
# all coefficients with clustered standard errors
print(coeftest(model1_h4, vcov = model1_h4_vcov))
# clean table without the dummies
table_model1_h4 <- make_table(model1_h4, model1_h4_vcov)
print(table_model1_h4)
# save the table
write.csv(table_model1_h4, "output/table_model1_h4.csv", row.names = FALSE, na = "")
cat("Saved output/table_model1_h4.csv\n")

# path a: usage to share watched (row of prev_minutes_per_day in Model 1 on the Model 2 sample)
path_a <- table_model1_h4[table_model1_h4$term == "prev_minutes_per_day", ]
# path b: share watched to engaged (row of share_watched in Model 2)
path_b <- table_model2[table_model2$term == "share_watched", ]
# the two paths side by side
paths <- data.frame(path        = c("a: usage to share watched", "b: share watched to engaged"),
                    coefficient = c(path_a$coefficient, path_b$coefficient),
                    std_error   = c(path_a$std_error, path_b$std_error),
                    p_value     = c(path_a$p_value, path_b$p_value)
                    )
print(paths)
# product of the two paths
cat("Product of path a and path b:", path_a$coefficient * path_b$coefficient, "\n")

# --- Checks for Model 1 --- #
# summary of Model 1 (holds the F-test and the R squared values)
model1_summary <- summary(model1)
# F-test: F-value with its two degrees of freedom
f_test <- model1_summary$fstatistic
# p-value of the F-test
f_p_value <- pf(f_test[1], f_test[2], f_test[3], lower.tail = FALSE)
cat("F-test:", f_test[1], "with", f_test[2], "and", f_test[3], "degrees of freedom,",
    "p-value:", format.pval(f_p_value), "\n")
# R squared and adjusted R squared
cat("R squared:", model1_summary$r.squared, "\n")
cat("Adjusted R squared:", model1_summary$adj.r.squared, "\n")
# variance inflation factors
print(vif(model1))

# the same random sample every time the script runs
set.seed(123)
# row numbers of a random sample of 20,000 views
plot_rows <- sample(nrow(main_data), 20000)
# predicted values and residuals of these views
predicted_values <- fitted(model1)[plot_rows]
residual_values <- resid(model1)[plot_rows]

# plot of predicted values against residuals
png("output/plot_model1_residuals.png", width = 800, height = 600)
plot(predicted_values, residual_values,
     xlab = "Predicted share watched",
     ylab = "Residual",
     main = "Model 1: predicted values against residuals")
# horizontal line at a residual of zero
abline(h = 0)
# close the PNG file
dev.off()
cat("Saved output/plot_model1_residuals.png\n")

# histogram of the residuals
png("output/plot_model1_histogram.png", width = 800, height = 600)
hist(residual_values,
     breaks = 50,
     xlab = "Residual",
     main = "Model 1: histogram of the residuals")
# close the PNG file
dev.off()
cat("Saved output/plot_model1_histogram.png\n")

# --- Checks for Model 2 --- #
# model with only an intercept
model2_null <- glm(engaged ~ 1,
                   family = binomial,
                   data = model2_data)
# likelihood ratio test of Model 2 against the model with only an intercept
print(lrtest(model2_null, model2))
# McFadden R squared = 1 - log likelihood of Model 2 / log likelihood of the intercept model
mcfadden <- 1 - as.numeric(logLik(model2)) / as.numeric(logLik(model2_null))
cat("McFadden R squared:", mcfadden, "\n")

# cut-off: the mean of engaged
cutoff <- mean(model2_data$engaged)
cat("Cut-off:", cutoff, "\n")
# predicted probability of engaged for every view
predicted_probability <- fitted(model2)
# predicted class: 1 if the probability is above the cut-off, else 0
predicted_engaged <- as.numeric(predicted_probability > cutoff)
# classification table: observed against predicted
classification <- table(observed = model2_data$engaged, predicted = predicted_engaged)
print(classification)
# share of the views that is classified correctly
cat("Correctly classified:", mean(predicted_engaged == model2_data$engaged), "\n")

# --- Robustness (a): Sessions per Day instead of Minutes per Day --- #
# Model 1 with prev_sessions_per_day
model1_sessions <- lm(share_watched ~ prev_sessions_per_day + log_video_length + log_position +
                          factor(donor_id) + factor(month),
                      data = main_data)
# variance matrix of the coefficients, clustered by donor-week
model1_sessions_vcov <- vcovCL(model1_sessions, cluster = ~ donor_week)
# clean table without the dummies
table_model1_sessions <- make_table(model1_sessions, model1_sessions_vcov)
print(table_model1_sessions)
# save the table
write.csv(table_model1_sessions, "output/table_robust_a_model1_sessions.csv", row.names = FALSE, na = "")
cat("Saved output/table_robust_a_model1_sessions.csv\n")

# Model 2 with prev_sessions_per_day
model2_sessions <- glm(engaged ~ share_watched + prev_sessions_per_day + log_video_length + log_position +
                           factor(donor_id) + factor(month),
                       family = binomial,
                       data = model2_data)
# TRUE if the estimation found a solution
cat("Model 2 with sessions converged:", model2_sessions$converged, "\n")
# variance matrix of the coefficients, clustered by donor-week
model2_sessions_vcov <- vcovCL(model2_sessions, cluster = ~ donor_week)
# clean table without the dummies
table_model2_sessions <- make_table(model2_sessions, model2_sessions_vcov)
# odds ratio = e to the power of the coefficient
table_model2_sessions$odds_ratio <- exp(table_model2_sessions$coefficient)
print(table_model2_sessions)
# save the table
write.csv(table_model2_sessions, "output/table_robust_a_model2_sessions.csv", row.names = FALSE, na = "")
cat("Saved output/table_robust_a_model2_sessions.csv\n")

# --- Robustness (b): Shares Added to the Outcome of Model 2 --- #
# Model 2 with engaged_with_shares as the outcome
model2_shares <- glm(engaged_with_shares ~ share_watched + prev_minutes_per_day + log_video_length + log_position +
                         factor(donor_id) + factor(month),
                     family = binomial,
                     data = model2_data)
# TRUE if the estimation found a solution
cat("Model 2 with shares converged:", model2_shares$converged, "\n")
# variance matrix of the coefficients, clustered by donor-week
model2_shares_vcov <- vcovCL(model2_shares, cluster = ~ donor_week)
# clean table without the dummies
table_model2_shares <- make_table(model2_shares, model2_shares_vcov)
# odds ratio = e to the power of the coefficient
table_model2_shares$odds_ratio <- exp(table_model2_shares$coefficient)
print(table_model2_shares)
# save the table
write.csv(table_model2_shares, "output/table_robust_b_model2_shares.csv", row.names = FALSE, na = "")
cat("Saved output/table_robust_b_model2_shares.csv\n")

# --- Robustness (c): Model 1 with All 12 Donors --- #
# Model 1 on all views of the file (donors 2 and 4 included)
model1_12donors <- lm(share_watched ~ prev_minutes_per_day + log_video_length + log_position +
                          factor(donor_id) + factor(month),
                      data = views)
# number of views and donors in this model
cat("Views:", nobs(model1_12donors), "| donors:", length(unique(views$donor_id)), "\n")
# variance matrix of the coefficients, clustered by donor-week
model1_12donors_vcov <- vcovCL(model1_12donors, cluster = ~ donor_week)
# clean table without the dummies
table_model1_12donors <- make_table(model1_12donors, model1_12donors_vcov)
print(table_model1_12donors)
# save the table
write.csv(table_model1_12donors, "output/table_robust_c_model1_12donors.csv", row.names = FALSE, na = "")
cat("Saved output/table_robust_c_model1_12donors.csv\n")

