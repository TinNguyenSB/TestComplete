def Test1():
  #Runs the "Orders" tested application.
  TestedApps.Orders.Run()
  TimeoutValue = Options.Run.Timeout
  Options.Run.Timeout = 8000
  #Posts an image to the test log.
  Path = Project.Path + "ProjectResources"
  # Creates a new folder
  aqFileSystem.CreateFolder(Path)
  sPathInclude = aqFileSystem.IncludeTrailingBackSlash(Path)
  #Log.Picture(Aliases.Orders.MainForm.ToolBar.Picture(), "", "", pmNormal, "",)
  pic = Log.Picture(Sys.Process("Orders").WinFormsObject("MainForm").WinFormsObject("ToolBar").Picture(),"Taking a picture")
  aqFileSystem.MoveFile(pic , sPathInclude + "1.jpg")
  TestedApps.TerminateAll();