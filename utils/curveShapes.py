import maya.cmds as cmds

def createText(text = "NO TEXT ENTERED", font = "Arial", name = "NO_NAME_ENTERED", colour = -1):
    
    # Creates a text curve based on the input string and font
    mainGrp   = cmds.textCurves(ch = 0, f = font, t = text)[0]
    # Gets all the nurbsCurve shapes under the main group
    shapes    = cmds.listRelatives(mainGrp, ad = True, type = "nurbsCurve")
    # Stores the main group for later cleanup
    shapeGrps = [mainGrp]
    # Creates a transform group to hold the final shapes
    grp       = cmds.createNode('transform', n=name )
    
    for n in range(len(shapes)): 
        # Get the parent transform of the current shape
        shapeGrp = cmds.listRelatives(shapes[n], p = True)[0]
        # Unparent to world to avoid hierarchy issues
        cmds.parent(shapeGrp, world = True)
        # Store the group for cleanup
        shapeGrps.append(shapeGrp)
        # Freeze transforms for all but the first shape
        if n != 0:
            cmds.xform(shapeGrp, ws = True, pivots = [0, 0, 0])
            cmds.makeIdentity(shapeGrp, apply = True, t = 1)
        # Apply override color if specified
        if colour != -1:
            cmds.setAttr(shapes[n] + ".overrideEnabled", 1)
            cmds.setAttr(shapes[n] + ".overrideColor", colour)

    # Parent all shapes under the new group and delete temporary groups created during process
    cmds.parent(shapes, grp, s = True, r = True)
    cmds.delete(shapeGrps)
    
    # Get the first shape's transform to center pivot
    curveGrp = cmds.listRelatives(shapes[0], p = True)[0]
    cmds.xform(curveGrp, centerPivots = True)
    # Get world-space rotate pivot for adjustment
    pos = cmds.xform(curveGrp, q = True, ws = True, rp = True)
    # Invert positions for proper alignment
    for n in range(len(pos)):
        temp = -pos[n]
        pos[n] = temp
    cmds.xform(curveGrp, ws = True, t = pos)
    cmds.makeIdentity(curveGrp, apply = True, t = 1)
    
    # Return shapes and the name of the parent group
    result = [shapes, name]
    
    return result

def createShape(shape = "", n = "customCurve", size = 1.0):

    # Dictionary to keep the points for shapes
    pointDict = {
        "cube":[1,[[-1, -1, -1], [ 1, -1, -1], [ 1,  1, -1], [-1,  1, -1],  # bottom square
                   [-1, -1, -1], [-1, -1,  1], [-1,  1,  1], [-1,  1, -1],  # left side
                   [-1,  1,  1], [ 1,  1,  1], [ 1,  1, -1],                # top square
                   [ 1,  1,  1], [ 1, -1,  1], [ 1, -1, -1],                # right side
                   [ 1, -1,  1], [-1, -1,  1]]                              # front square
               ],                            
        "gear":[1,[[ 0.92,  0.19, 0.0], [ 1.12,  0.19, 0.0], [ 1.12, -0.19, 0.0], [ 0.92, -0.19, 0.0], 
                   [ 0.79, -0.52, 0.0], [ 0.93, -0.66, 0.0], [ 0.66, -0.93, 0.0], [ 0.52, -0.79, 0.0], 
                   [ 0.19, -0.92, 0.0], [ 0.19, -1.12, 0.0], [-0.19, -1.12, 0.0], [-0.19, -0.92, 0.0],
                   [-0.52, -0.79, 0.0], [-0.66, -0.93, 0.0], [-0.93, -0.66, 0.0], [-0.79, -0.52, 0.0],
                   [-0.92, -0.19, 0.0], [-1.12, -0.19, 0.0], [-1.12,  0.19, 0.0], [-0.92,  0.19, 0.0],
                   [-0.79,  0.52, 0.0], [-0.93,  0.66, 0.0], [-0.66,  0.93, 0.0], [-0.52,  0.79, 0.0],
                   [-0.17,  0.92, 0.0], [-0.19,  1.12, 0.0], [ 0.19,  1.12, 0.0], [ 0.19,  0.92, 0.0],
                   [ 0.52,  0.79, 0.0], [ 0.66,  0.93, 0.0], [ 0.93,  0.66, 0.0], [ 0.79,  0.52, 0.0],
                   [ 0.79,  0.52, 0.0], [ 0.92,  0.19, 0.0]]
               ],
        "sphere":[1,[[ 0.00,  0.00,  3.80], [ 0.00,  1.90,  3.29], [ 0.00,  3.29,  1.90], [ 0.00,  3.80,  0.00], [ 0.00,  3.29, -1.90],
                     [ 0.00,  1.90, -3.29], [ 0.00,  0.00, -3.80], [ 0.00, -1.90, -3.29], [ 0.00, -3.29, -1.90], [ 0.00, -3.80,  0.00],
                     [ 0.00, -3.29,  1.90], [ 0.00, -1.90,  3.29], [ 0.00,  0.00,  3.80], [ 2.69,  0.00,  2.69], [ 3.80,  0.00,  0.00],
                     [ 2.69,  0.00, -2.69], [ 0.00,  0.00, -3.80], [-2.69,  0.00, -2.69], [-3.80,  0.00,  0.00], [-3.29,  1.90,  0.00],
                     [-1.90,  3.29,  0.00], [ 0.00,  3.80,  0.00], [ 1.90,  3.29,  0.00], [ 3.29,  1.90,  0.00], [ 3.80,  0.00,  0.00],
                     [ 3.29, -1.90,  0.00], [ 1.90, -3.29,  0.00], [ 0.00, -3.80,  0.00], [-1.90, -3.29,  0.00], [-3.29, -1.90,  0.00],
                     [-3.80,  0.00,  0.00], [-2.69,  0.00,  2.69], [ 0.00,  0.00,  3.80]]
                 ]
    
    }

    # Warn if shape is not found    
    if shape not in pointDict:
        cmds.warning("<" + shape + "> NOT FOUND")
        return None

    # Scale the points for the size        
    points = pointDict[shape][1]
    p = [[x * size, y * size, z * size] for x, y, z in points]

    # Create the curve in Maya
    return cmds.curve(n = n, p = p, d = pointDict[shape][0])