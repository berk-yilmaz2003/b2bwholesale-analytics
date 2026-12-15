# From the project root, run Rscript analysis/pricing.R after prepare.py.
# Optional argument: an original pricing export, with symbols used for display only.
args <- commandArgs(trailingOnly = TRUE)
path <- if (length(args)) args[1] else "private/pricing.csv"
d <- read.csv(path, fileEncoding = "UTF-8-BOM", stringsAsFactors = FALSE)
d$Unit_Selling_Price <- as.numeric(sub("^[£€] *", "", d$Unit_Selling_Price))
stopifnot(nrow(d) == 985, !anyDuplicated(d$Transaction_ID),
          all(d$Quantity_sold > 0), all(d$Unit_Selling_Price > 0),
          sum(d$Transaction_ID == "T0968") == 1)
ordinary <- subset(d, Transaction_ID != "T0968")
simple <- Unit_Selling_Price ~ Quantity_sold
product <- update(simple, . ~ . + factor(Product_ID))
both <- update(product, . ~ . + factor(Year))
fits <- list(baseline = lm(simple, d), product = lm(product, d),
             product_ex_order = lm(product, ordinary),
             product_year_ex_order = lm(both, ordinary))
# HC3 sandwich covariance. Each transaction has weight one.
summarize_fit <- function(model) {
  x <- model.matrix(model)
  infl <- residuals(model) / (1 - hatvalues(model))
  bread <- summary(model)$cov.unscaled
  v <- bread %*% crossprod(x * infl) %*% bread
  beta <- unname(coef(model)["Quantity_sold"])
  se <- sqrt(v["Quantity_sold", "Quantity_sold"])
  data.frame(n = nobs(model), beta = beta, hc3_se = se,
             p = 2 * pt(-abs(beta / se), df.residual(model)),
             r2 = summary(model)$r.squared)
}
out <- do.call(rbind, lapply(fits, summarize_fit))
print(out)
write.csv(data.frame(model = rownames(out), out), "results/pricing.csv", row.names = FALSE)
