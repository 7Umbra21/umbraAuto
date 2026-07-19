import maya.cmds as cmds
from umbra_controls.utils import curveShapes, utils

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

    #If statement to determind if user request for pole vector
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

        AC = shoulder to wrist
        bLine = elbow to AC
        pvCtrl

        #Applies the pole vector
        cmds.poleVectorConstraint(pvCtrl, ikHandler)
        
    #Hides the ik joints      
    cmds.setAttr(ikJnts[0] + ".visibility", 0)
        
    #Return lists in a tuple: one for controls, another for FK joints  
    return ctrls, ikJnts