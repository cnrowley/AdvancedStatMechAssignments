# plot.R: phi-psi plot for glycine dipeptide: red dots plus density contour lines.
# Needs the ggplot2 package (install it once with: Rscript ../install.R).
# Run with:  Rscript plot.R   (writes glycine.pdf)

library(ggplot2)   # a plotting package

# open a PDF file to draw into
pdf("glycine.pdf", width=3.25, height=3)
# read the colvars output: column 2 = phi, column 3 = psi (degrees)
data=read.table('digly.colvars.traj',  header=FALSE)
attach(data)

df = data.frame(V2, V3)
colnames(df) = c("phi","psi")

#dev.new(width=3.25, height=4, unit="in")

# build the plot: red points, contour lines of point density, axes -180 to 180
sp <- ggplot(data=df, aes(phi,psi)) + geom_point(colour="red", size=0.1) 
sp + geom_density_2d()  + theme_linedraw() + labs(x=expression(phi), y=expression(psi)) + scale_y_continuous( limits = c(-180,180), expand = c(0,0) ) + scale_x_continuous( limits = c(-180,180), expand = c(0,0) )

#axis(side = 2,
#     ## Rotate the labels.
#     las = 2,
#     ## Adjust the label position.
#     mgp = c(2, 0.75, 0))

dev.off()          # close the file

