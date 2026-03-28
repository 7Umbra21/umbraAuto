import maya.cmds as cmds
from umbraAuto.utils import curveShapes

def getSelectedObjects():
    # Get the list of selected objects in the scene
    selectedObjects = cmds.ls(sl = True)
    return selectedObjects

def getChildren(obj, list = None):
    if list is None:
        list = []
    list.append(obj)
    children = cmds.listRelatives(obj, c = True, f = False) or []
    if children:
        getChildren(children[0], list = list)
    return list

def getName(name, targetString = "", replacementString = ""):
    n = name
    output = n.replace(targetString, replacementString)
    return output

def createControl(jnt, name = None,
                  shape = "", 
                  aim   = [1, 0, 0], 
                  loc   = None,
                  size  = 1.0, 
                  color = "yellow", 
                  matchRotation = True):
    if name is None:
        name = getName(jnt, "jnt", "ctrl")
    # Dictionary for the color
    colorDict = {
        "blue":6, "magenta":9, "red":13, 
        "green":14, "white":16, "yellow":17, 
        "cyan":18
    }
    # Creates the control
    if shape == "circle":
        ctrl = cmds.circle(n = name, nr = aim, r = size)[0]
    elif shape == "square":
        ctrl = cmds.nurbsSquare(n = name, nr = aim, r = size)[0]
    else:
        ctrl = curveShapes.createShape(shape = shape, n = name, size = size)
    # Stores the control's shape node to set the color
    ctrlShape = cmds.listRelatives(ctrl, c=True, f=True)[0]
    # Sets the color for the control
    cmds.setAttr(ctrlShape + ".overrideEnabled", 1)
    cmds.setAttr(ctrlShape + ".overrideColor", colorDict[color])
    # Groups the control at [0, 0, 0] if no location inputted
    if loc is None:
        # Groups control to keep translate and rotation at zero and have the offset amounts in the group
        grp = cmds.group(ctrl, n = getName(name, "ctrl", "ctrlGrp"))
        # Matches the group with the joint location
        cmds.matchTransform(grp, jnt,
                            position = True,
                            rotation = matchRotation,
                            scale    = False )
    
    else:
        # Get the world position where the pivot should be placed
        pivotLoc = cmds.xform(jnt, q = True, ws = True, t = True)
        # Moves the control to the location inputted
        cmds.xform(ctrl, ws = True, t = loc)
        # Moves the control's pivot to the joint's location
        cmds.xform(ctrl, pivots = (pivotLoc[0], pivotLoc[1], pivotLoc[2]), worldSpace = True)
        #
    # Deletes any creation history
    cmds.delete(ctrl, ch = True)
    # Returns the control and group
    return ctrl, grp