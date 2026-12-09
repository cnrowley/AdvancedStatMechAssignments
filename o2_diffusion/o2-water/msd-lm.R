# msd-lm.R: mean-squared displacement (MSD) of O2 in water against time.
# The slope of the straight-line fit through the origin gives the diffusion coefficient (MSD = 6 D t).
# Run with:  Rscript msd-lm.R   (writes msd-lm.pdf)


pdf("msd-lm.pdf", width=3.25, height=4)
# column 1 = time (fs), column 2 = MSD (Angstrom^2)
mydata=read.table('water.txt',  header=FALSE)
attach(mydata)

#dev.new(width=3.25, height=4, unit="in")

# straight-line fit through the origin; summary() prints the slope
mydata.lm2 <- lm(V2 ~ 0 + V1, data=mydata)
summary(mydata.lm2) 

plot(V1, V2, lty="solid", type="l", col="red", xlab="time (fs)", ylab="MSD (\uc5^2)", yaxt="n")


#axis(side = 2,
#     ## Rotate the labels.
#     las = 2,
#     ## Adjust the label position.
#     mgp = c(2, 0.75, 0))

dev.off()

