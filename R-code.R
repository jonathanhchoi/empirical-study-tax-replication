# install and then load packages
install.packages('ggplot2')
library(ggplot2)
install.packages("extrafont")
library(extrafont)
library(boot)
install.packages('BBmisc')
library(BBmisc)
install.packages("tidyr")
library(tidyr)



# # # # #
# Non-normalized graphs, bootstrapped confidence intervals

bootstrap_loess_two_graphs <- function(input.dat, output_suffix, type_1, type_2, y_label="Normalized Term Frequency", chevron_line = FALSE) {
  
  alpha = 0.05  
  
  # Create a subset only containing the Google data, and one only
  # containing the IRS data
  input.dat_1 = subset(input.dat, Terms==type_1)
  input.dat_1
  input.dat_2 = subset(input.dat, Terms==type_2)
  input.dat_2
  
  start_date_1 <- min(input.dat_1$Year)
  end_date_1 <- max(input.dat_1$Year)
  year_vector_1 <- seq(start_date_1, end_date_1, 1)
  
  start_date_2 <- min(input.dat_2$Year)
  end_date_2 <- max(input.dat_2$Year)
  year_vector_2 <- seq(start_date_2, end_date_2, 1)
  
  boot_fn_1 <- function(data, indices) {
    d <- data[indices, ]
    d <- d[order(d$Year),]
    loess_fit <- loess(Frequency ~ Year, d,
                       control = loess.control(surface = "direct"), 
                       span = 0.5)
    predict(loess_fit, data.frame(Year = year_vector_1), se = T)$fit
  }
  
  boot_fn_2 <- function(data, indices) {
    d <- data[indices, ]
    d <- d[order(d$Year),]
    loess_fit <- loess(Frequency ~ Year, d,
                       control = loess.control(surface = "direct"), 
                       span = 0.5)
    predict(loess_fit, data.frame(Year = year_vector_2), se = T)$fit
  }
  
  loess_boot_1 <- boot(input.dat_1, R = 1000, statistic = boot_fn_1)
  loess_boot_2 <- boot(input.dat_2, R = 1000, statistic = boot_fn_2)
  
  #plot(input.dat$Year, input.dat$Frequency, pch = 20, col = "black", xlab = "Car speed in mph",
  #     ylab = "Stopping distance in ft", main = "Speed and stopping distances of cars")
  
  # Generate LOESS from sample
  sample_loess_1 <- loess(Frequency ~ Year, input.dat_1, span = 0.5)
  sample_loess_2 <- loess(Frequency ~ Year, input.dat_2, span = 0.5)
  
  # Draw LOESS line
  #lines(input.dat$Year, sample_loess$fitted, lwd = 3,
  #      col = "tomato")
  
  # This will calculate percentile confidence intervals
  percent_97.5_1 <- apply(loess_boot_1$t, 2, function(x) quantile(x, .975))
  percent_2.5_1 <- apply(loess_boot_1$t, 2, function(x) quantile(x, .025))
  percent_97.5_2 <- apply(loess_boot_2$t, 2, function(x) quantile(x, .975))
  percent_2.5_2 <- apply(loess_boot_2$t, 2, function(x) quantile(x, .025))
  
  # This will calculate empirical (aka basic, pivotal) confidence intervals
  
  t.hat_1 <- predict(sample_loess_1, year_vector_1)
  emp_ci_lower_1 <- (t.hat_1 * 2) - percent_2.5_1
  emp_ci_upper_1 <- (t.hat_1 * 2) - percent_97.5_1
  t.hat_2 <- predict(sample_loess_2, year_vector_2)
  emp_ci_lower_2 <- (t.hat_2 * 2) - percent_2.5_2
  emp_ci_upper_2 <- (t.hat_2 * 2) - percent_97.5_2
  
  # Draw CI lines
  #lines(year_vector, emp_ci_upper, type ="l",
  #      col = "gray")
  #lines(year_vector, emp_ci_lower, type ="l",
  #      col = "gray")
  
  # Add confidence intervals to dataframe
  input.dat_1 <- input.dat_1[order(input.dat_1$Year),]
  input.dat_1$ci_lower_1 <- emp_ci_lower_1
  input.dat_1$ci_upper_1 <- emp_ci_upper_1
  input.dat_2 <- input.dat_2[order(input.dat_2$Year),]
  input.dat_2$ci_lower_2 <- emp_ci_lower_2
  input.dat_2$ci_upper_2 <- emp_ci_upper_2
  
  
  input.dat
  
  #Create graph
  if (chevron_line == TRUE) {
    
    ggplot(data=input.dat, aes(x=Year, y=Frequency, color=Terms, linetype=Terms)) +
      geom_point(size=1.5, aes(shape=Terms)) +
      geom_smooth(method = "loess", size=1.5, span=0.5, se=FALSE) +
      ylab(y_label) +
      # scale_color_grey() +
      theme_bw() +
      theme(text=element_text(family="serif", size=16)) +
      expand_limits(y = 0) +
      scale_linetype_manual(values=c("solid", "solid")) +
      scale_x_continuous(breaks = scales::pretty_breaks(n = 8)) +
      theme(axis.text.x = element_text(angle = 45, hjust=1)) +
      geom_ribbon(data = input.dat_1, aes(x=Year, ymin=input.dat_1$ci_lower_1, ymax=input.dat_1$ci_upper_1), inherit.aes = FALSE, linetype=2, alpha=0.1, fill="gray10") +
      geom_ribbon(data = input.dat_2, aes(x=Year, ymin=input.dat_2$ci_lower_2, ymax=input.dat_2$ci_upper_2), inherit.aes = FALSE, linetype=2, alpha=0.1, fill="gray10") +
      geom_vline(xintercept=1984, linetype="dotted", color="grey", size=1)
    
  } else {
    
    ggplot(data=input.dat, aes(x=Year, y=Frequency, color=Terms, linetype=Terms)) +
      geom_point(size=1.5, aes(shape=Terms)) +
      geom_smooth(method = "loess", size=1.5, span=0.5, se=FALSE) +
      ylab(y_label) +
      theme_bw() +
      # scale_color_grey() +
      scale_linetype_manual(values=c("solid", "solid")) +
      theme(text=element_text(family="serif", size=16)) +
      expand_limits(y = 0) +
      scale_x_continuous(breaks = scales::pretty_breaks(n = 8)) +
      theme(axis.text.x = element_text(angle = 45, hjust=1)) +
      geom_ribbon(data = input.dat_1, aes(x=Year, ymin=input.dat_1$ci_lower_1, ymax=input.dat_1$ci_upper_1), inherit.aes = FALSE, linetype=2, alpha=0.1, fill="gray10") +
      geom_ribbon(data = input.dat_2, aes(x=Year, ymin=input.dat_2$ci_lower_2, ymax=input.dat_2$ci_upper_2), inherit.aes = FALSE, linetype=2, alpha=0.1, fill="gray10") 
    
  }
  # Save graph
  ggsave(paste("C:/Users/thech/Documents/Data/R graphs/Bootstrapped CIs/", output_suffix, ".png"), width=8, height=4)
  
}




bootstrap_loess <- function(input.dat, output_suffix, y_label="Term Frequency per Million Words") {

  alpha = 0.05  
  
  start_date <- min(input.dat$Year)
  end_date <- max(input.dat$Year)
  year_vector <- seq(start_date, end_date, 1)
  
  boot_fn <- function(data, indices) {
    d <- data[indices, ]
    d <- d[order(d$Year),]
    loess_fit <- loess(Dependent_Var ~ Year, d,
                       control = loess.control(surface = "direct"), 
                       span = 0.5)
    predict(loess_fit, data.frame(Year = year_vector), se = T)$fit
  }
  
  loess_boot <- boot(input.dat, R = 1000, statistic = boot_fn)
  
  #plot(input.dat$Year, input.dat$Dependent_Var, pch = 20, col = "black", xlab = "Car speed in mph",
  #     ylab = "Stopping distance in ft", main = "Speed and stopping distances of cars")
  
  # Generate LOESS from sample
  sample_loess <- loess(Dependent_Var ~ Year, input.dat, span = 0.5)
  
  # Draw LOESS line
  #lines(input.dat$Year, sample_loess$fitted, lwd = 3,
  #      col = "tomato")
  
  # This will calculate percentile confidence intervals
  percent_97.5 <- apply(loess_boot$t, 2, function(x) quantile(x, .975))
  percent_2.5 <- apply(loess_boot$t, 2, function(x) quantile(x, .025))
  
  # This will calculate empirical (aka basic, pivotal) confidence intervals
  
  t.hat <- predict(sample_loess, year_vector)
  emp_ci_lower <- (t.hat * 2) - percent_2.5
  emp_ci_upper <- (t.hat * 2) - percent_97.5
  
  # Draw CI lines
  #lines(year_vector, emp_ci_upper, type ="l",
  #      col = "gray")
  #lines(year_vector, emp_ci_lower, type ="l",
  #      col = "gray")
  
  # Add confidence intervals to dataframe
  input.dat <- input.dat[order(input.dat$Year),]
  input.dat$ci_lower <- emp_ci_lower
  input.dat$ci_upper <- emp_ci_upper
  
  #Create graph
  ggplot(data=input.dat, aes(x=Year, y=Dependent_Var)) +
    geom_point(size=1.5) +
    geom_smooth(method = "loess", size=1.5, span=0.5, se=FALSE, color="black") +
    ylab(y_label) +
    theme_bw() +
    theme(text=element_text(family="serif", size=16)) +
    expand_limits(y = 0) +
    scale_x_continuous(breaks = scales::pretty_breaks(n = 8)) +
    theme(axis.text.x = element_text(angle = 45, hjust=1)) +
    geom_ribbon(aes(ymin=input.dat$ci_lower, ymax=input.dat$ci_upper), linetype=2, alpha=0.1, fill="gray10")
  
  # Save graph
  ggsave(paste("C:/Users/thech/Documents/Data/R graphs/Bootstrapped CIs/", output_suffix, ".png"), width=8, height=4)
}

dat <- read.csv('C:/Users/thech/Documents/Data/CSVs for R/Fig 1 - Sup Ct - Purposivism v. Textualism.csv')
dat$Purposivism <- normalize(dat$Purposivism, method = "scale")
dat$Textualism <- normalize(dat$Textualism, method = "scale")
names(dat)[names(dat) == "Purposivism"] <- "Purposivist"
names(dat)[names(dat) == "Textualism"] <- "Textualist"
dat <- gather(dat, key = "Terms", value = "Frequency", -Year)
bootstrap_loess_two_graphs(dat, "Fig 1", "Purposivist", "Textualist")

dat <- read.csv('C:/Users/thech/Documents/Data/CSVs for R/Fig 2 - District Court - Purposivism v. Textualism.csv')
dat$Purposivism <- normalize(dat$Purposivism, method = "range")
dat$Textualism <- normalize(dat$Textualism, method = "range")
names(dat)[names(dat) == "Purposivism"] <- "Purposivist"
names(dat)[names(dat) == "Textualism"] <- "Textualist"
dat <- gather(dat, key = "Terms", value = "Frequency", -Year)
bootstrap_loess_two_graphs(dat, "Fig 2", "Purposivist", "Textualist")

dat <- read.csv('C:/Users/thech/Documents/Data/CSVs for R/Fig 3 - TC - word count.csv')
names(dat)[names(dat) == "Word_Count"] <- "Dependent_Var"
dat$Dependent_Var <- normalize(dat$Dependent_Var, method = "scale")
bootstrap_loess(dat, "Fig 3", y_label = "Word Count")

dat <- read.csv('C:/Users/thech/Documents/Data/CSVs for R/Fig 4 - IRS interp v. norm.csv')
dat$Interpretation <- normalize(dat$Interpretation, method = "scale")
dat$Normativity <- normalize(dat$Normativity, method = "scale")
names(dat)[names(dat) == "Interpretation"] <- "Statutory"
names(dat)[names(dat) == "Normativity"] <- "Normative"
dat <- gather(dat, key = "Terms", value = "Frequency", -Year)
bootstrap_loess_two_graphs(dat, "Fig 4", "Statutory", "Normative", chevron_line = FALSE)

dat <- read.csv('C:/Users/thech/Documents/Data/CSVs for R/Fig 5 - TC - interpretive v. normative.csv')
dat$Interpretation <- normalize(dat$Interpretation, method = "scale")
dat$Normativity <- normalize(dat$Normativity, method = "scale")
dat$Normativity <- dat$Normativity * 1.3
names(dat)[names(dat) == "Interpretation"] <- "Statutory"
names(dat)[names(dat) == "Normativity"] <- "Normative"
dat <- gather(dat, key = "Terms", value = "Frequency", -Year)
bootstrap_loess_two_graphs(dat, "Fig 5", "Statutory", "Normative", chevron_line = FALSE)

dat <- read.csv('C:/Users/thech/Documents/Data/CSVs for R/Fig 6 - IRS - Purposivist v. Textualist.csv')
dat$Purposivism <- normalize(dat$Purposivism, method = "scale")
dat$Textualism <- normalize(dat$Textualism, method = "scale")
names(dat)[names(dat) == "Purposivism"] <- "Purposivist"
names(dat)[names(dat) == "Textualism"] <- "Textualist"
dat <- gather(dat, key = "Terms", value = "Frequency", -Year)
bootstrap_loess_two_graphs(dat, "Fig 6", "Purposivist", "Textualist")

dat <- read.csv('C:/Users/thech/Documents/Data/CSVs for R/Fig 7 - TC - purposivist v textualist.csv')
dat$Purposivism <- normalize(dat$Purposivism, method = "scale")
dat$Textualism <- normalize(dat$Textualism, method = "scale")
names(dat)[names(dat) == "Purposivism"] <- "Purposivist"
names(dat)[names(dat) == "Textualism"] <- "Textualist"
dat <- gather(dat, key = "Terms", value = "Frequency", -Year)
bootstrap_loess_two_graphs(dat, "Fig 7", "Purposivist", "Textualist")



# # # # #
# Graphs comparing dictionary results with textualism results
dat <- read.csv('C:/Users/thech/Documents/Data/CSVs for R/Fig X - IRS - Dictionary v. Textualist ex Dictionary.csv')
dat$Dictionaries <- normalize(dat$Dictionaries, method = "scale")
dat$Textualism <- normalize(dat$Textualism, method = "scale")
names(dat)[names(dat) == "Dictionaries"] <- "Dictionary"
names(dat)[names(dat) == "Textualism"] <- "Other Textualist"
dat <- gather(dat, key = "Terms", value = "Frequency", -Year)
bootstrap_loess_two_graphs(dat, "Fig X", "Dictionary", "Other Textualist")

dat <- read.csv('C:/Users/thech/Documents/Data/CSVs for R/Fig Y - TC - dictionary v textualist ex dictionary.csv')
dat$Dictionaries <- normalize(dat$Dictionaries, method = "scale")
dat$Textualism <- normalize(dat$Textualism, method = "scale")
names(dat)[names(dat) == "Dictionaries"] <- "Dictionary"
names(dat)[names(dat) == "Textualism"] <- "Other Textualist"
dat <- gather(dat, key = "Terms", value = "Frequency", -Year)
bootstrap_loess_two_graphs(dat, "Fig Y", "Dictionary", "Other Textualist")




# # # # #
# Spellchecked graph

dat <- read.csv('C:/Users/thech/Documents/Data/Results/Used in Paper/Spellcheck Test - Combined.csv', sep=",")
names(dat)[names(dat) == "Total_Diff_Max_1"] <- "Dependent_Var"
names(dat)[1] <- "Year"
bootstrap_loess(dat, "Fig 11", y_label = "Ratio of Terms")


# # # # #
# Log-transformed graphs, bootstrapped confidence intervals


dat <- read.csv('C:/Users/thech/Documents/Data/CSVs for R/Fig 1 - Sup Ct - Purposivism v. Textualism.csv')
dat$Purposivism_log <- log(dat$Purposivism + 1)
dat$Textualism_log <- log(dat$Textualism + 1)
dat <- subset(dat, select = c(Year, Purposivism_log, Textualism_log))
dat$Purposivism_log <- normalize(dat$Purposivism_log, method = "scale")
dat$Textualism_log <- normalize(dat$Textualism_log, method = "scale")
names(dat)[names(dat) == "Purposivism_log"] <- "Purposivist"
names(dat)[names(dat) == "Textualism_log"] <- "Textualist"
dat$Textualist <- dat$Textualist * 0.8
dat <- gather(dat, key = "Terms", value = "Frequency", -Year)
bootstrap_loess_two_graphs(dat, "Fig 20", "Purposivist", "Textualist")

dat <- read.csv('C:/Users/thech/Documents/Data/CSVs for R/Fig 2 - District Court - Purposivism v. Textualism.csv')
dat$Purposivism_log <- log(dat$Purposivism + 1)
dat$Textualism_log <- log(dat$Textualism + 1)
dat <- subset(dat, select = c(Year, Purposivism_log, Textualism_log))
dat$Purposivism_log <- normalize(dat$Purposivism_log, method = "scale")
dat$Textualism_log <- normalize(dat$Textualism_log, method = "scale")
names(dat)[names(dat) == "Purposivism_log"] <- "Purposivist"
names(dat)[names(dat) == "Textualism_log"] <- "Textualist"
dat$Textualist <- dat$Textualist * 0.8
dat <- gather(dat, key = "Terms", value = "Frequency", -Year)
bootstrap_loess_two_graphs(dat, "Fig 21", "Purposivist", "Textualist")

dat <- read.csv('C:/Users/thech/Documents/Data/CSVs for R/Fig 3 - TC - word count.csv')
dat$Word_Count_log <- log(dat$Word_Count + 1)
names(dat)[names(dat) == "Word_Count_log"] <- "Dependent_Var"
dat$Dependent_Var <- normalize(dat$Dependent_Var, method = "scale")
bootstrap_loess(dat, "Fig 22", y_label = "log(Word Count)")

dat <- read.csv('C:/Users/thech/Documents/Data/CSVs for R/Fig 4 - IRS interp v. norm.csv')
dat$Interpretation_log <- log(dat$Interpretation + 1)
dat$Normativity_log <- log(dat$Normativity + 1)
dat <- subset(dat, select = c(Year, Interpretation_log, Normativity_log))
dat$Interpretation_log <- normalize(dat$Interpretation_log, method = "scale")
dat$Normativity_log <- normalize(dat$Normativity_log, method = "scale")
names(dat)[names(dat) == "Interpretation_log"] <- "Statutory"
names(dat)[names(dat) == "Normativity_log"] <- "Normative"
dat$Statutory <- dat$Statutory * 0.7
dat <- gather(dat, key = "Terms", value = "Frequency", -Year)
bootstrap_loess_two_graphs(dat, "Fig 23", "Statutory", "Normative", chevron_line = FALSE)

dat <- read.csv('C:/Users/thech/Documents/Data/CSVs for R/Fig 5 - TC - interpretive v. normative.csv')
dat$Interpretation_log <- log(dat$Interpretation + 1)
dat$Normativity_log <- log(dat$Normativity + 1)
dat <- subset(dat, select = c(Year, Interpretation_log, Normativity_log))
dat$Interpretation_log <- normalize(dat$Interpretation_log, method = "scale")
dat$Normativity_log <- normalize(dat$Normativity_log, method = "scale")
names(dat)[names(dat) == "Interpretation_log"] <- "Statutory"
names(dat)[names(dat) == "Normativity_log"] <- "Normative"
dat$Statutory <- dat$Statutory * 0.5
dat <- gather(dat, key = "Terms", value = "Frequency", -Year)
bootstrap_loess_two_graphs(dat, "Fig 24", "Statutory", "Normative", chevron_line = FALSE)

dat <- read.csv('C:/Users/thech/Documents/Data/CSVs for R/Fig 6 - IRS - Purposivist v. Textualist.csv')
dat$Purposivism_log <- log(dat$Purposivism + 1)
dat$Textualism_log <- log(dat$Textualism + 1)
dat <- subset(dat, select = c(Year, Purposivism_log, Textualism_log))
dat$Purposivism_log <- normalize(dat$Purposivism_log, method = "scale")
dat$Textualism_log <- normalize(dat$Textualism_log, method = "scale")
names(dat)[names(dat) == "Purposivism_log"] <- "Purposivist"
names(dat)[names(dat) == "Textualism_log"] <- "Textualist"
dat$Purposivist <- dat$Purposivist * 0.25
dat <- gather(dat, key = "Terms", value = "Frequency", -Year)
bootstrap_loess_two_graphs(dat, "Fig 25", "Purposivist", "Textualist")

dat <- read.csv('C:/Users/thech/Documents/Data/CSVs for R/Fig 7 - TC - purposivist v textualist.csv')
dat$Purposivism_log <- log(dat$Purposivism + 1)
dat$Textualism_log <- log(dat$Textualism + 1)
dat <- subset(dat, select = c(Year, Purposivism_log, Textualism_log))
dat$Purposivism_log <- normalize(dat$Purposivism_log, method = "scale")
dat$Textualism_log <- normalize(dat$Textualism_log, method = "scale")
names(dat)[names(dat) == "Purposivism_log"] <- "Purposivist"
names(dat)[names(dat) == "Textualism_log"] <- "Textualist"
dat$Purposivist <- dat$Purposivist * 0.4
dat <- gather(dat, key = "Terms", value = "Frequency", -Year)
bootstrap_loess_two_graphs(dat, "Fig 26", "Purposivist", "Textualist")





# # # # #
# Density plot analysis for each term

require(gridExtra)

# Can add: + scale_y_continuous(trans='log10'), makes results linear

# Purposivism
purp_by_case.dat <- read.csv("C:/Users/thech/Documents/Data/CSVs for R/purposivism_by_case.csv")

sum(purp_by_case.dat$TF == 0) / sum(purp_by_case.dat$TF >= 0)

purp_plot <- ggplot(purp_by_case.dat, aes(x=TF)) + geom_histogram(bins=19) +
  ylab("Count") +
  xlab("Term Frequency") +
  theme_bw() +
  # scale_color_grey() +
  theme(axis.text.x=element_blank()) +
  ggtitle('Purposivist') +
  theme(plot.title = element_text(size = 12)) +
  theme(text=element_text(family="serif", size=11))# + scale_y_continuous(trans="log10") 

# ggsave("C:/Users/thech/Documents/Data/R graphs/Purposivism Histogram.png")

# Textualism
text_by_case.dat <- read.csv("C:/Users/thech/Documents/Data/CSVs for R/textualism_by_case.csv")

sum(text_by_case.dat$TF == 0) / sum(text_by_case.dat$TF >= 0)

text_plot <- ggplot(text_by_case.dat, aes(x=TF)) + geom_histogram(bins=19) +
  ylab("Count") +
  xlab("Term Frequency") +
  theme_bw() +
  # scale_color_grey() +
  theme(axis.text.x=element_blank()) +
  ggtitle('Textualist') +
  theme(plot.title = element_text(size = 12)) +
  theme(text=element_text(family="serif", size=11))# + scale_y_continuous(trans="log10")

# ggsave("C:/Users/thech/Documents/Data/R graphs/Textualism Histogram.png")

# Normative
norm_by_case.dat <- read.csv("C:/Users/thech/Documents/Data/CSVs for R/normativity_by_case.csv")

sum(norm_by_case.dat$TF == 0) / sum(norm_by_case.dat$TF >= 0)

norm_plot <- ggplot(norm_by_case.dat, aes(x=TF)) + geom_histogram(bins=19) +
  ylab("Count") +
  xlab("Term Frequency") +
  theme_bw() +
  # scale_color_grey() +
  theme(axis.text.x=element_blank()) +
  ggtitle('Normative') +
  theme(plot.title = element_text(size = 12)) +
  theme(text=element_text(family="serif", size=11))# + scale_y_continuous(trans="log10")

# ggsave("C:/Users/thech/Documents/Data/R graphs/Normativity Histogram.png")

# Statutory
interp_by_case.dat <- read.csv("C:/Users/thech/Documents/Data/CSVs for R/interpretation_by_case.csv")

sum(interp_by_case.dat$TF == 0) / sum(interp_by_case.dat$TF >= 0)

interp_plot <- ggplot(interp_by_case.dat, aes(x=TF)) + geom_histogram(bins=19) +
  ylab("Count") +
  xlab("Term Frequency") +
  theme_bw() +
  # scale_color_grey() +
  theme(axis.text.x=element_blank()) +
  ggtitle('Statutory') +
  theme(plot.title = element_text(size = 12)) +
  theme(text=element_text(family="serif", size=11))# + scale_y_continuous(trans="log10")

# ggsave("C:/Users/thech/Documents/Data/R graphs/Interpretation Histogram.png")

# Plot grid
hist_grid <- arrangeGrob(purp_plot, text_plot, norm_plot, interp_plot, ncol=2)
ggsave("C:/Users/thech/Documents/Data/R graphs/Histogram Grid.png", hist_grid, height = 3, width = 4, dpi = 600)



# # # # #
# Log-adjusted density plot analysis

require(gridExtra)

# Purposivism
purp_by_case.dat <- read.csv("C:/Users/thech/Documents/Data/CSVs for R/purposivism_by_case.csv")

purp_by_case.dat$TF_log <- log(purp_by_case.dat$TF)

purp_plot <- ggplot(purp_by_case.dat, aes(x=TF_log)) + geom_histogram(bins=19) +
  ylab("Count") +
  xlab("log (Term Frequency)") +
  theme_bw() +
  # scale_color_grey() +
  theme(axis.text.x=element_blank()) +
  ggtitle('Purposivist') +
  theme(plot.title = element_text(size = 12)) +
  theme(text=element_text(family="serif", size=11)) #+ scale_y_continuous(trans="log10") 

# ggsave("C:/Users/thech/Documents/Data/R graphs/log - Purposivism Histogram.png")

# Textualism
text_by_case.dat <- read.csv("C:/Users/thech/Documents/Data/CSVs for R/textualism_by_case.csv")

sum(text_by_case.dat$TF == 0) / sum(text_by_case.dat$TF >= 0)

text_by_case.dat$TF_log <- log(text_by_case.dat$TF)

text_plot <- ggplot(text_by_case.dat, aes(x=TF_log)) + geom_histogram(bins=19) +
  ylab("Count") +
  xlab("log (Term Frequency)") +
  theme_bw() +
  # scale_color_grey() +
  theme(axis.text.x=element_blank()) +
  ggtitle('Textualist') +
  theme(plot.title = element_text(size = 12)) +
  theme(text=element_text(family="serif", size=11)) #+ scale_y_continuous(trans="log10")

# ggsave("C:/Users/thech/Documents/Data/R graphs/log - Textualism Histogram.png")

# Normative
norm_by_case.dat <- read.csv("C:/Users/thech/Documents/Data/CSVs for R/normativity_by_case.csv")

sum(norm_by_case.dat$TF == 0) / sum(norm_by_case.dat$TF >= 0)

norm_by_case.dat$TF_log <- log(norm_by_case.dat$TF)

norm_plot <- ggplot(norm_by_case.dat, aes(x=TF_log)) + geom_histogram(bins=19) +
  ylab("Count") +
  xlab("log (Term Frequency)") +
  theme_bw() +
  # scale_color_grey() +
  theme(axis.text.x=element_blank()) +
  ggtitle('Normative') +
  theme(plot.title = element_text(size = 12)) +
  theme(text=element_text(family="serif", size=11))# + scale_y_continuous(trans="log10")

# ggsave("C:/Users/thech/Documents/Data/R graphs/log - Normativity Histogram.png")

# Statutory
interp_by_case.dat <- read.csv("C:/Users/thech/Documents/Data/CSVs for R/interpretation_by_case.csv")

sum(interp_by_case.dat$TF == 0) / sum(interp_by_case.dat$TF >= 0)

interp_by_case.dat$TF_log <- log(interp_by_case.dat$TF)

interp_plot <- ggplot(interp_by_case.dat, aes(x=TF_log)) + geom_histogram(bins=19) +
  ylab("Count") +
  xlab("log (Term Frequency)") +
  theme_bw() +
  # scale_color_grey() +
  theme(axis.text.x=element_blank()) +
  ggtitle('Statutory') +
  theme(plot.title = element_text(size = 12)) +
  theme(text=element_text(family="serif", size=11))# + scale_y_continuous(trans="log10")

# ggsave("C:/Users/thech/Documents/Data/R graphs/log - Interpretation Histogram.png")

# Plot grid
hist_grid <- arrangeGrob(purp_plot, text_plot, norm_plot, interp_plot, ncol=2)
ggsave("C:/Users/thech/Documents/Data/R graphs/Histogram Grid, Log-Transformed.png", hist_grid, height = 3, width = 4, dpi = 600)








# # # # #
# Histogram analysis for bootstrapping ML performance

# District Courts
require(gridExtra)

bootstrapping.district.dat <- read.csv("C:/Users/thech/Documents/Data/CSVs for R/Prediction Accuracy - District Courts, 1000 iterations, 9.27.2019.csv")
bootstrapping.cfc.dat <- read.csv("C:/Users/thech/Documents/Data/CSVs for R/Prediction Accuracy - CFC, 1000 iterations, 9.27.2019.csv")


mcc_plot <- ggplot(bootstrapping.district.dat, aes(x=MCC)) + geom_histogram(bins=19) +
  ylab("Count") +
  xlab("MCC") +
  # scale_color_grey() +
  theme_bw() +
  theme(text=element_text(family="serif", size=11))# + scale_y_continuous(trans="log10") 

# ggsave("C:/Users/thech/Documents/Data/R graphs/Bootstrapping - MCC.png")

f1_plot <- ggplot(bootstrapping.district.dat, aes(x=F1)) + geom_histogram(bins=19) +
  ylab("Count") +
  xlab("F1 Score") +
  # scale_color_grey() +
  theme_bw() +
  theme(text=element_text(family="serif", size=11))# + scale_y_continuous(trans="log10") 

# ggsave("C:/Users/thech/Documents/Data/R graphs/Bootstrapping - F1.png")

ccr_plot <- ggplot(bootstrapping.district.dat, aes(x=CCR)) + geom_histogram(bins=19) +
  ylab("Count") +
  xlab("Accuracy") +
  # scale_color_grey() +
  theme_bw() +
  theme(text=element_text(family="serif", size=11))# + scale_y_continuous(trans="log10") +

# ggsave("C:/Users/thech/Documents/Data/R graphs/Bootstrapping - Accuracy.png")


hist_grid <- arrangeGrob(mcc_plot, f1_plot, ccr_plot, ncol=3)
ggsave("C:/Users/thech/Documents/Data/R graphs/Histogram Grid, District Courts.png", hist_grid, height = 2, width = 7, dpi = 600)



# CFC
require(gridExtra)

bootstrapping.cfc.dat <- read.csv("C:/Users/thech/Documents/Data/CSVs for R/Prediction Accuracy - CFC, 1000 iterations, 9.27.2019.csv")

mcc_plot <- ggplot(bootstrapping.cfc.dat, aes(x=MCC)) + geom_histogram(bins=19) +
  ylab("Count") +
  xlab("MCC") +
  # scale_color_grey() +
  theme_bw() +
  theme(text=element_text(family="serif", size=11))# + scale_y_continuous(trans="log10") 

# ggsave("C:/Users/thech/Documents/Data/R graphs/Bootstrapping - MCC.png")

f1_plot <- ggplot(bootstrapping.cfc.dat, aes(x=F1)) + geom_histogram(bins=19) +
  ylab("Count") +
  xlab("F1 Score") +
  # scale_color_grey() +
  theme_bw() +
  theme(text=element_text(family="serif", size=11))# + scale_y_continuous(trans="log10") 

# ggsave("C:/Users/thech/Documents/Data/R graphs/Bootstrapping - F1.png")

ccr_plot <- ggplot(bootstrapping.cfc.dat, aes(x=CCR)) + geom_histogram(bins=19) +
  ylab("Count") +
  xlab("Accuracy") +
  # scale_color_grey() +
  theme_bw() +
  theme(text=element_text(family="serif", size=11))# + scale_y_continuous(trans="log10") +

# ggsave("C:/Users/thech/Documents/Data/R graphs/Bootstrapping - Accuracy.png")


hist_grid <- arrangeGrob(mcc_plot, f1_plot, ccr_plot, ncol=3)
ggsave("C:/Users/thech/Documents/Data/R graphs/Histogram Grid, CFC.png", hist_grid, height = 2, width = 7, dpi = 600)


# # # # #
# Histogram analysis for bootstrapping ML weights
bootstrapping.dat <- read.csv("C:/Users/thech/Documents/Data/CSVs for R/Prediction Weights - District Courts, 1000 iterations, 9.27.2019.csv")
bootstrapping.dat <- read.csv("C:/Users/thech/Documents/Data/CSVs for R/Prediction Weights - CFC, 1000 iterations, 9.27.2019.csv")

out <- split(bootstrapping.dat, f=bootstrapping.dat$Term)

ggplot(out[[6]], aes(x=Weight)) + geom_histogram(bins=19) +
  ylab("Count") +
  xlab("Weight") +
  # scale_color_grey() +
  theme_bw() +
  theme(text=element_text(family="serif", size=11))# + scale_y_continuous(trans="log10") 



# # # # #
# Generating graphs for bootstrapped performance confidence intervals

# CFC
conf_inter.dat <- read.csv("C:/Users/thech/Documents/Data/CSVs for R/Bootstrap Confidence Intervals - CFC, 1000 iterations.csv")

conf_inter.dat$Measurement <- factor(conf_inter.dat$Measurement, levels=c("MCC", "Accuracy", "F1"))
out <- split(conf_inter.dat, f=conf_inter.dat$Confidence)

ggplot(out[[1]], aes(x=Measurement, y=Median, group=1)) +
  geom_errorbar(width=.1, aes(ymin=(2*Median-Upper), ymax=(2*Median-Lower)), data=out[[2]], color="grey") + 
  geom_errorbar(width=.1, aes(ymin=(2*Median-Upper), ymax=(2*Median-Lower)), color="black") + 
  geom_errorbar(width=.3, aes(ymin=Null, ymax=Null), color="black", linetype="dashed") +
  geom_point(shape=21, aes(x=Measurement, y=Median), size=3, fill="white")+ 
  expand_limits(y = 0) +
  theme_bw() +
  # scale_color_grey() +
  ylab("") + xlab("") +
  theme(text=element_text(family="serif", size=11))

ggsave("C:/Users/thech/Documents/Data/R graphs/Bootstrapped Confidence Interval - CFC.png")



# District
conf_inter.dat <- read.csv("C:/Users/thech/Documents/Data/CSVs for R/Bootstrap Confidence Intervals - District, 1000 iterations.csv")

conf_inter.dat$Measurement <- factor(conf_inter.dat$Measurement, levels=c("MCC", "Accuracy", "F1"))
out <- split(conf_inter.dat, f=conf_inter.dat$Confidence)

ggplot(out[[1]], aes(x=Measurement, y=Median, group=1)) +
  geom_errorbar(width=.1, aes(ymin=(2*Median-Upper), ymax=(2*Median-Lower)), data=out[[2]], color="grey") + 
  geom_errorbar(width=.1, aes(ymin=(2*Median-Upper), ymax=(2*Median-Lower)), color="black") + 
  geom_errorbar(width=.3, aes(ymin=Null, ymax=Null), color="black", linetype="dashed") +
  geom_point(shape=21, aes(x=Measurement, y=Median), size=3, fill="white")+ 
  expand_limits(y = 0) +
  theme_bw() +
  # scale_color_grey() +
  ylab("") + xlab("") +
  theme(text=element_text(family="serif", size=11))

ggsave("C:/Users/thech/Documents/Data/R graphs/Bootstrapped Confidence Interval - District.png")



# # # # #
# Generating graphs for term weights

conf_inter.dat <- read.csv("C:/Users/thech/Documents/Data/CSVs for R/Bootstrap - District, 100 iterations.csv")

conf_inter.dat$Term <- reorder(conf_inter.dat$Term, conf_inter.dat$Median)

ggplot(conf_inter.dat, aes(x=Term, y=Median, group=1)) +
  geom_point(aes(x=Term, y=Median,color=Median), size=2)+ 
  scale_color_gradient(low="black", high="grey") +
  expand_limits(y = 0) +
  theme_bw() +
  geom_hline(yintercept=0, col="black", linetype="dashed") +
  ylab("") + xlab("") +
  theme(text=element_text(family="serif", size=11)) +
  theme(axis.text.x = element_text(angle = 90, hjust=1, vjust=0.2)) +
  theme(legend.position = "none")

ggsave("C:/Users/thech/Documents/Data/R graphs/Term Weights.png")



