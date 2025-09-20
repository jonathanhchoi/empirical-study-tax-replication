* OLS Model

reg tf_mill isdemocrat if isdemocrat != -1, cluster(judge_num)
reg tf_mill yearappointed, cluster(judge_num)
reg tf_mill taxpayerwins if taxpayerwins != -1, cluster(judge_num)

reghdfe tf_mill isdemocrat yearappointed taxpayerwins if isdemocrat != -1 & taxpayerwins != -1, absorb(yearofopinion) cluster(judge_num)

reghdfe tf_mill taxpayerwins if taxpayerwins != -1, absorb(judge_num yearofopinion) vce(cluster judge_num)

* Two part model
twopm tf_mill isdemocrat if isdemocrat != -1, firstpart(logit) secondpart(glm, family(poisson) link(log))) vce(cluster judge_num) 
margins, dydx(*)

fvset base 2005 yearofopinion
twopm tf_mill isdemocrat yearappointed taxpayerwins i.yearofopinion if isdemocrat != -1 & taxpayerwins != -1, firstpart(logit) secondpart(glm, family(poisson) link(log))) vce(cluster judge_num)
margins, dydx(*)

fvset base 2005 yearofopinion
twopm tf_mill taxpayerwins i.judge_num i.yearofopinion if taxpayerwins != -1, firstpart(logit) secondpart(glm, family(poisson) link(log))) vce(cluster judge_num)
margins, dydx(*)

* Logged two-part model for semi-elasticities
gen ln_tf_mill = ln(tf_mill + 1)
fvset base 2005 yearofopinion
twopm ln_tf_mill isdemocrat yearappointed taxpayerwins i.yearofopinion if isdemocrat != -1 & taxpayerwins != -1, firstpart(logit) secondpart(glm, family(poisson) link(log))) vce(cluster judge_num)
margins, dydx(*)

* Modified Park test
* Note that first regression is set to Gaussian and second and third are set to Poisson
* Gaussian seems to be a better fit for the first regression, but Poisson is used for all 3 for consistency
twopm tf_mill isdemocrat if isdemocrat != -1, firstpart(logit) secondpart(glm, family(poisson) link(log))) vce(cluster judge_num) 
predict yhat
gen tf_mill_resid = tf_mill - yhat
gen tf_mill_var = tf_mill_resid ^ 2
gen ln_yhat = ln(yhat)
glm tf_mill_var ln_yhat, link(log) family(poisson) robust
test ln_yhat = 0

fvset base 2005 yearofopinion
twopm tf_mill isdemocrat yearappointed taxpayerwins i.yearofopinion if isdemocrat != -1 & taxpayerwins != -1, firstpart(logit) secondpart(glm, family(poisson) link(log))) vce(cluster judge_num)
predict yhat_b
gen tf_mill_resid_b = tf_mill - yhat_b
gen tf_mill_var_b = tf_mill_resid_b ^ 2
gen ln_yhat_b = ln(yhat_b)
glm tf_mill_var_b ln_yhat_b, link(log) family(poisson) robust
test ln_yhat_b = 1

fvset base 2005 yearofopinion
twopm tf_mill taxpayerwins i.judge_num i.yearofopinion if taxpayerwins != -1, firstpart(logit) secondpart(glm, family(poisson) link(log))) vce(cluster judge_num)
predict yhat_c
gen tf_mill_resid_c = tf_mill - yhat_c
gen tf_mill_var_c = tf_mill_resid_c ^ 2
gen ln_yhat_c = ln(yhat_c)
glm tf_mill_var_c ln_yhat_c, link(log) family(poisson) robust
test ln_yhat_c = 1

* Deprecated model using logged OLS, with bootstrapping standard errors to estimate unconditional marginal effects
capture program drop dydx_boot
program define dydx_boot, eclass
	twopm tf_mill taxpayerwins i.judge_num i.yearofopinion if taxpayerwins != -1, firstpart(logit) secondpart(regress, log)
	margins, dydx(*) predict(duan) nose post
	end
bootstrap _b, seed(14) reps(1000): dydx_boot

* Deprecated model using logged OLS, with bootstrapping standard errors to estimate unconditional marginal effects
capture program drop dydx_boot
program define dydx_boot, eclass
	twopm tf_mill isdemocrat yearappointed taxpayerwins i.yearofopinion if isdemocrat != -1 & taxpayerwins != -1, firstpart(logit) secondpart(regress, log)
	margins, dydx(*) predict(duan) nose post
	end
bootstrap _b, seed(14) reps(1000): dydx_boot

* Deprecated zero-inflated poisson models

zip tf_mill isdemocrat if isdemocrat != -1, inflate(_cons) vce(robust)

zip tf_mill taxpayerwins if taxpayerwins != -1, inflate(_cons) vce(robust)

zip tf_mill yearappointed, inflate(_cons) vce(robust)

zip tf_mill yearofopinion, inflate(_cons) vce(robust)

zip tf_mill isdemocrat taxpayerwins yearappointed yearofopinion if isdemocrat != -1 & taxpayerwins != -1, inflate(_cons) vce(robust) 

zinb tf_mill isdemocrat taxpayerwins i.yearofopinion i.judge_num if isdemocrat != -1 & taxpayerwins != -1, inflate(_cons) vce(robust)

gen tf_log = log(1 + tf)