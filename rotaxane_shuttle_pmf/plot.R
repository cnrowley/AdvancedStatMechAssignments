# plot.R: PMF of the rotaxane shuttle, protonated (blue) and deprotonated (red).
# Run with:  Rscript plot.R   (writes rotaxane.pdf)


pdf("rotaxane.pdf", width=3.25, height=4)
#par(mar = c(2, 3, 0, 3)) 
# each file: column 1 = z (Angstrom), column 2 = PMF (kcal/mol); lines starting with # are comments
deprot_pmf <- read.csv(file = 'deprotonated/pmf_deprotonated.pmf', col.names = c("z", "pmf"), header=FALSE, comment.char = '#', sep = '')
prot_pmf <- read.csv(file = 'protonated/pmf_protonated.pmf', col.names = c("z", "pmf"), header=TRUE, comment.char = '#', sep = '')

plot(deprot_pmf$z, deprot_pmf$pmf,  lty="solid", type="l", col="red", xlab=expression(paste("z (", ring(A), ")")), ylab="PMF (kcal/mol)",  ylim=c(0, 15))
# add the protonated curve to the same axes
lines(prot_pmf$z, prot_pmf$pmf, col="blue", type="l")

legend("top", legend=c("deprotonated", "protonated"), col=c('red', 'blue'), bty="n", lwd=c(2,2), cex = 0.8)
dev.off()

