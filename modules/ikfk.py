#IK/FK Switch Script by Justin Song

import maya.cmds as cmds
from umbraAuto.utils import curveShapes, utils
#Imports the maya module to create and attach the nodes needed for this script to function
#Imports functions from curveShapes and utils in the AutoRig to create controls

def makeFK(inputJnts = None, size = 5.0, color = "red"):   
    """
    This function creates FK chain controls for the input joints.
    
    Parameters:
    - inputJnts: List of joints to build FK controls for
    - size: The size of the FK controls (Default is 5.0)
    - color: The color of the FK controls (Default is red)
    
    The script works by:
    1. Renaming the joints to include the "fk" suffix.
    2. Creating circle-shaped controls and parent groups.
    3. Parent-constraining the joints to their respective controls.
    4. Hiding the FK joints for cleaner scene management.
    5. Parenting the controls in a way that establishes a proper FK chain.
    
    Returns a tuple with a list with FK controls and a list with FK joints.
    """
    
    #Setup Variables for storing FK joints, controls, and groups
    fkJnts = []
    ctrls = []
    grps = []

    #Main loop to create FK controls and set up constraints
    for jnt in inputJnts:
        #Renames the fk joint and append it to a list
        newName = cmds.rename(jnt, utils.getName(jnt, "jnt1", "jnt_fk"))
        fkJnts.append(newName)
        #Create a curve control
        #Parents to a group that keeps the control's translate and rotation at zero.
        ctrl, grp = utils.createControl(newName, shape = "circle", size = size, color = color)
        #Stores controls and groups to their own list to setup the fk chain later
        ctrls.append(ctrl)
        grps.append(grp)
        #Constraint the joint to the control
        cmds.parentConstraint(ctrl, newName)

    #Hides the fk joints   
    cmds.setAttr(fkJnts[0] + ".visibility", 0)
    #Sets up the fk chain
    for ctrl, grp in zip(ctrls[:-1], grps[1:]):
        cmds.parent(grp, ctrl)

    #Return lists in a tuple: one for controls, another for FK joints     
    return ctrls,fkJnts
    
def makeIK(inputJnts = None ,size = 5.0, color = "magenta", pv = True, namePrefix = "", foot = False):   
    """
    This function creates IK for the input joints.
    
    Parameters:
    - inputJnts: List of joints to build IK for
    - size: The size of the IK control (Default is 5.0)
    - color: The color of the IK control (Default is magenta)
    - pv: Boolean to create a pole vector (Default is True)
    - namePrefix: Optional prefix for naming controls (Default is "")
    - foot: Boolean to determine if this setup is for foot, for hands if False (Default is False)
    
    The script works by:
    1. Renaming the joints to include the "ik" suffix.
    2. Creating an IK handle for the joint chain.
    3. Creating a control for the end joint (cube or circle, depending on if it's for a foot or hand).
    4. Optionally creating a pole vector control to control the knee/elbow.
    5. Parent-constraining the IK handle to the control.
    6. Hiding the IK handle for cleaner scene management.
    
    Returns a tuple with a list with IK controls and a list with IK joints.
    """
    
    #Setup Variables for storing IK joints and controls
    ikJnts = []
    ctrls = []

    #Renames each joint and stores them in the ikJnts list
    for jnt in inputJnts:           
        newName = cmds.rename(jnt, utils.getName(jnt, "jnt1", "jnt_ik"))
        ikJnts.append(newName)
    
    #Takes the first and last joint and creates the IK handle
    ikHandler = cmds.ikHandle(n  = namePrefix + "_ikHandle",
                              sj = ikJnts[0], 
                              ee = ikJnts[-1])[0]
    
    aim = [1, 0, 0]  #Default aim
    #Sets the shape and size depending on the limb
    if foot: #For foots, it creates a circle control at the wrist's location aiming up
        shape = "circle"
        aim = [0, 1, 0]
    else: #For hands/default, it creates a cube control at the wrist's location
        shape = "cube"
        size = size / 2.0

    ctrl = utils.createControl(ikJnts[-1], 
                              shape = shape, 
                              aim   = aim,
                              size  = size, 
                              color = color,
                              matchRotation = False)[0]

    #Adds IK control to the list
    ctrls.append(ctrl)

    #Parents IK handler to control so it can be controlled by the control
    cmds.parent(ikHandler, ctrl)
    #Hides IK handler
    cmds.setAttr(ikHandler + ".visibility", 0)

    #Creates pole vector if needed
    if pv:
        #Create a temporary locator for the pole vector control
        tempPV = cmds.createNode("transform")
        tempPVGrp = cmds.group(tempPV)

        #PointConstrain tempPVGrp to all IKJnts
        cmds.pointConstraint(ikJnts[0], ikJnts[1], ikJnts[2], tempPVGrp)

        #AimConstraint tempPVGrp to elbow/knee
        cmds.aimConstraint(ikJnts[1], 
                           tempPVGrp, 
                           aimVector   = (1, 0, 0), 
                           upVector    = (0, 1, 0), 
                           worldUpType = "scene")

        #Moves tempPV pass the elbow/knee
        cmds.move(10, 0, 0, tempPV, relative = True, objectSpace = True)

        #Create pvCtrl based on the loc of the tempPV
        pvCtrl = utils.createControl(tempPV, 
                                     name  = namePrefix + "_pv_ctrl",
                                     shape = "sphere", 
                                     size  = size / 10.0, 
                                     color = color,
                                     matchRotation = False)[0]
        
        #Adds the pole vector control to the list of controls
        ctrls.append(pvCtrl)

        #Clean up the temporary locator group and all it's children
        cmds.delete(tempPVGrp)

        #Applies the pole vector
        cmds.poleVectorConstraint(pvCtrl, ikHandler)
        
    #Hides the ik joints      
    cmds.setAttr(ikJnts[0] + ".visibility", 0)
        
    #Return lists in a tuple: one for controls, another for FK joints  
    return ctrls, ikJnts
    
def build(locs = [], namePrefix = "", pv = True, size = 1.0):
    """
    This function builds a joint chain based on the input locator positions.
    
    Parameters:
    - locs: List of locators to define joint positions.
    - namePrefix: Optional prefix for naming joints and controls (default is "").
    - pv: Boolean to create a pole vector (default is True).
    - size: The size for the created joints (default is 1.0).
    
    The script works by:
    1. Creating joints at each locator position.
    2. Setting up aim constraints to align the joints correctly.
    3. Creating FK and IK systems for the joint chain.
    4. Setting up an IK/FK switch control with visibility connections.
    
    Returns:
    - None (directly sets up the joint, FK, and IK systems in the scene).
    """

    #Create joints based on the locator positions
    jnts = []
    for i, loc in enumerate(locs):
        pos = cmds.xform(loc, q = True, ws = True, t = True)
        cmds.select(clear = True)
        jnt = cmds.joint(p = pos, n = utils.getName(loc, "loc", "jnt"))
        tempLoc = None
        #If this is not the last locator, create a temporary locator to help orient the joints
        if i < len(locs) - 1:

            #Creates a temporary locator to calculate the orientation
            tempLoc = cmds.spaceLocator()[0]
            cmds.xform(tempLoc, ws = True, t = pos)

            #Uses aimConstraint temporarily to orient the joint
            cmds.aimConstraint(locs[i + 1], 
                               tempLoc, 
                               aimVector     = (1, 0, 0), 
                               upVector      = (0, 1, 0), 
                               worldUpType   = "vector", 
                               worldUpVector = (0, 1, 0))
            
            #Transfers the calculated rotation values to the joint orientation
            rx = cmds.getAttr(tempLoc + ".rotateX")
            ry = cmds.getAttr(tempLoc + ".rotateY")
            rz = cmds.getAttr(tempLoc + ".rotateZ")
            cmds.setAttr(jnt + ".jointOrientX", rx)
            cmds.setAttr(jnt + ".jointOrientY", ry)
            cmds.setAttr(jnt + ".jointOrientZ", rz)
        else:
            #Uses the previous joint orientation for the last joint
            cmds.matchTransform(jnt, jnts[-1], pos=False, rot=True)



        #Parents the joint to the previous joint to form a chain
        if i > 0:
            cmds.select(clear = True)
            cmds.parent(jnt, jnts[-1])

        #Deletes the tempLoc if it was created in the scene
        if tempLoc:
            cmds.delete(tempLoc)

        jnts.append(jnt)

    #Duplicates the base joint chain for FK and IK systems
    fkCtrls, fkJnts = makeFK(cmds.duplicate(jnts, f = False, rc = True),
                             size = size + 4.0)
    ikCtrls, ikJnts = makeIK(cmds.duplicate(jnts, f = False, rc = True),
                             pv = pv, 
                             namePrefix = namePrefix, 
                             size = size + 4.0)
        
    #Creates text shapes used for the IK/FK switch indicator    
    fkText = curveShapes.createText(text = "FK", name = "fk", colour = 13)
    ikText = curveShapes.createText(text = "IK", name = "ik", colour = 17)
  
    #Creates the IK/FK switch control 
    ikfkSwitch = cmds.group(em = True, n = namePrefix + "_IkFkSwitch")
    cmds.addAttr(at = "float", ln = "IkFkSwitch", min = 0.0, max = 1.0, k = True)
    
    #Creates a reverse node used to invert the switch value
    reverse = cmds.createNode("reverse", n = namePrefix + "_reverseNode")
    cmds.connectAttr(ikfkSwitch + ".IkFkSwitch", reverse + ".inputX")

    #Creates the IK/FK switch control shapes
    gear = curveShapes.createShape(shape = "gear", size = size)
    gearShape = cmds.listRelatives(gear, children = True, shapes = True)[0]
    cmds.setAttr(gearShape + ".overrideEnabled", 1)
    cmds.setAttr(gearShape + ".overrideColor", 6)

    #Stores FK and IK text shapes    
    curves = fkText[0] + ikText[0]
    #Stores the groups in wasteBin
    wasteBin = [fkText[1], ikText[1]]

    #Determines which objects are visible depending on the IK/FK switch
    visibilitySets = [(fkCtrls, reverse + ".outputX"),
                      (ikCtrls, ikfkSwitch +".IkFkSwitch"),
                      (fkText[0], reverse + ".outputX"),
                      (ikText[0], ikfkSwitch + ".IkFkSwitch")]
          
    #Connects the attributes  
    for shapes, node in visibilitySets:
        for shape in shapes:
            cmds.connectAttr(node, shape + ".visibility")

    #Stores the gear shapes   
    curves.append(gearShape)
    #Stores the gear group in wasteBin
    wasteBin.append(gear)
    
    #Parents the curve shapes under the IK/FK switch group
    cmds.parent(curves, ikfkSwitch, s = True, r = True)

    #Scales and positions the switch near the end joint
    s = 2.0 + size
    cmds.scale(s, s, s, ikfkSwitch) 
    cmds.pointConstraint(jnts[-1], ikfkSwitch, o = [0, -10, 0] )
    cmds.matchTransform(ikfkSwitch, ikCtrls[0], ry = True)

    #Deletes the empty groups
    cmds.delete(wasteBin)
        
    #Creates IK/FK blending for each joint using a parent constraint
    for n in range(len(jnts)):
        constraintNode = cmds.parentConstraint(fkJnts[n], 
                                               ikJnts[n],
                                               jnts[n], 
                                               n = jnts[n] + "_parentConstrain")[0]

        #Connects the switch to the constraint weights, FK = W0, IK = W1
        cmds.connectAttr(reverse + ".outputX", 
                         constraintNode + "." + fkJnts[n] + "W0")  
        cmds.connectAttr(ikfkSwitch+".IkFkSwitch", 
                         constraintNode + "." + ikJnts[n] + "W1")  
        

    #Grouping the main elements in the IF/FK switch
    switchGrp   = cmds.group(ikfkSwitch, n = namePrefix + "_switchCtrlGrp")
    jntsGrp     = cmds.group(jnts[0],    n = namePrefix + "_drivenJntsGrp")
    fkJntsGrp   = cmds.group(fkJnts[0],  n = namePrefix + "_jntsGrp_fk")
    ikJntsGrp   = cmds.group(ikJnts[0],  n = namePrefix + "_jntsGrp_ik")
    firstFkGrp = cmds.listRelatives(fkCtrls[0], parent=True)[0]
    firstIkGrp = cmds.listRelatives(ikCtrls[0], parent=True)[0]
    allObjects  = [switchGrp, jntsGrp, fkJntsGrp, ikJntsGrp, firstFkGrp, firstIkGrp]
    #If pole vector exist, include it in the group
    if pv:
        allObjects.append(cmds.listRelatives(ikCtrls[1], parent=True)[0])

    # Create a single group for the entire IK/FK rig (Will be changed to the module group in the full AutoRig)
    cmds.group(allObjects, n=namePrefix + "_IkFkGrp")  