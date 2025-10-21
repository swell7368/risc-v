ThisBuild / scalaVersion := "2.13.10"
ThisBuild / version := "1.0.0"
ThisBuild / organization := "edu.rv32i"

lazy val root = (project in file("."))
  .settings(
    name := "rv32i-5stage-cpu",
    libraryDependencies ++= Seq(
      "edu.berkeley.cs" %% "chisel3" % "3.6.0",
      "edu.berkeley.cs" %% "chiseltest" % "0.6.0" % Test,
      "org.scalatest" %% "scalatest" % "3.2.15" % Test
    ),
    scalacOptions ++= Seq(
      "-language:reflectiveCalls",
      "-deprecation",
      "-feature",
      "-Xcheckinit",
      "-encoding", "utf8"
    ),
    addCompilerPlugin("edu.berkeley.cs" % "chisel3-plugin" % "3.6.0" cross CrossVersion.full)
  )
