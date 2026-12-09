# plot-simple.R: phi-psi scatter plot for alanine dipeptide (dots only, no contours).
# Run with:  Rscript plot-simple.R   (writes alanine.pdf)


# open a PDF file to draw into (3.25 x 3 inches)
pdf("alanine.pdf", width=3.25, height=3)
# read the colvars output: column 2 = phi, column 3 = psi (degrees)
data=read.table('diala.colvars.traj',  header=FALSE)
attach(data)

# put the two columns in a table with readable names
df = data.frame(V2, V3)
colnames(df) = c("phi","psi")

#dev.new(width=3.25, height=4, unit="in")
# scatter plot: one small dot per saved frame
plot(df$phi, df$psi,   xlab="phi ", ylab="psi", xlim=c(-180,180), ylim=c(-180,180), pch=20, cex=0.1)

dev.off()          # close the file

