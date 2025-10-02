// build.sbt
ThisBuild / scalaVersion := "2.13.10"
ThisBuild / version := "1.0.0"
ThisBuild / organization := "rv32i"

lazy val root = (project in file("."))
  .settings(
    name := "rv32i-core",
    libraryDependencies ++= Seq(
      "edu.berkeley.cs" %% "chisel3" % "3.6.0",
      "edu.berkeley.cs" %% "chiseltest" % "0.6.0" % "test",
      "org.scalatest" %% "scalatest" % "3.2.15" % "test"
    ),
    scalacOptions ++= Seq(
      "-language:reflectiveCalls",
      "-deprecation",
      "-feature",
      "-Xcheckinit",
      "-Ymacro-annotations"
    ),
    addCompilerPlugin("edu.berkeley.cs" % "chisel3-plugin" % "3.6.0" cross CrossVersion.full)
  )
