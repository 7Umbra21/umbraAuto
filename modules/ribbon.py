#Ribbon Creation by Justin Song

import maya.cmds as cmds
#Imports the maya module to create and attach the nodes needed for this script to function

def build (w           = 20.0, 
           namePrefix  = "", 
           numOfJnt    = 19, 
           numOfCtrl   = 7, 
           bonusJoints = 0, 
           isolated    = False):
    """
    This function creates a ribbon control with 5 parameters
    - w takes in a float variable which determines the width of the ribbon created
    - namePrefix takes in a string that is added to the start of everything created with this script
    - numOfJnt takes in an integer which is the number of joints being bind to the geo
    - numOfCtrl takes in an integer which create the number of joints that controls the ribbon
    - bonusJoints takes in an integer which creates any custom joints the user may need *Ex sitbelt buckle*
    - isolated takes boolean and determines if the first two and last two joints that controls the ribbon gets separated or not
    
    The script uses a node based creation where it takes the required attributes from ribbonAttachGrp/main
    group and creates a distance where 0 is the start and 1 is the end, next it spreads the joints on the 
    curve while using am aim constrain that keeps the rotation of where the joint is relative to the ribbon. 
    After all the joints are spread out, it then spreads a new list of joints that controls the ribbon 
    with skinbind.
    
    The attributes in the ribbonAttachGrp/main group are:
    - globalScale controls the scale of the joints binded to the geo
    - pathStart determines starting point of the jointa binded to the geo
    - pathEnd determines ending point of the jointa binded to the geo
    - offset moves the joints along the nurb until they reach pathEnd or pathStart
    """

    #Creates the nurb/ribbon with the Y-axis as its normal then saves the name so it can be access later on
    nurbsP = cmds.nurbsPlane(ax = [0,1,0], 
                             lr = 0.025, 
                             u  = 6, w = w, 
                             n  = namePrefix+"baseRibbon")[0]+"Shape"
    
    #Calculates how far each joint needs to be spread out
    remapGap = 1/(numOfJnt-1)
    #Creates the groups where everything is going to be located
    mainGrp   = cmds.group(em = True, n = namePrefix+"ribbonAttachGrp")
    attachGrp = cmds.group(em = True, n = namePrefix+"nurbsAttachGrp", p = mainGrp)
    ctrlGrp   = cmds.group(em = True, n = namePrefix+"ctrlJntGrp")
    #Parents the nurb/ribbon into the main group
    ribbonParent = cmds.parent(nurbsP, mainGrp)
    
    #Selects the main group and adds the necessary attributes
    cmds.select(mainGrp)
    #The usage of the attributes are explain in the block comment above
    cmds.addAttr(at = "float", ln = "globalScale", k = True)
    cmds.addAttr(at = "float", ln = "pathStart", k = True)
    cmds.addAttr(at = "float", ln = "pathEnd", k = True)
    cmds.addAttr(at = "float", ln = "offset", k = True)
    cmds.setAttr(mainGrp+".pathEnd", 1)
    cmds.setAttr(mainGrp+".globalScale", 1)
    
    """
    This for loop loops for every joint that will be binded to the geo plus the bonus joints the user 
    has added in.
    
    It first creates a empty group then creates a remapValue node contains the correct distance of how
    much each joint should be separated by while making sure its location can be controlled by Path
    Start and Path End. Next it add the output with the offset from the main group and using a Clamp 
    node, makeing sure it does not pass 1. Then it uses a pointOnSurfaceInfo node to make the empty
    group attached to the ribbon and also uses an aim constrain to constrain the rotation of the group
    lastly, it creates the joint that will be binded to geo and places in the empty group
    """
    for i in range(numOfJnt+bonusJoints):
        #Initializing variables
        rGap = 0
        num = ""
        radi = 0.5
        lockNum = 0
        
        #Uses an if else statement to separate joints and additional joints the user wants
        if i < numOfJnt:
            rGap = i*remapGap
            num = str(i + 1)
        else:
            lockNum += 1
            num = "Lock"+str(lockNum)
            radi = 0.7
        
        #Creates the empty group and nodes
        grpName    = cmds.group(em = True, 
                                n  = namePrefix+'nurbAttach'+num, 
                                p  = attachGrp)
        remap      = cmds.createNode("remapValue", 
                                     n = namePrefix+"remapValue"+num)
        add        = cmds.createNode("addDoubleLinear", 
                                     n = namePrefix+"addDoubleLinear"+num)
        clamp      = cmds.createNode("clamp", 
                                     n = namePrefix+"clamp"+num)
        pointToSur = cmds.createNode("pointOnSurfaceInfo", 
                                     n = namePrefix+"pointOnSurfaceInfo"+num)
        aim        = cmds.createNode("aimConstraint", 
                                     n = namePrefix+"aimConstraint"+num)
        #Places the aim constraint into the group created above
        aimParent  = cmds.parent(aim, grpName)
        
        #Sets and connect all the attribute with the nodes
        cmds.connectAttr( mainGrp+".pathEnd", remap+".outputMax")
        cmds.connectAttr( mainGrp+".pathStart", remap+".outputMin")
        cmds.setAttr    ( remap+".inputValue", rGap)
        cmds.connectAttr( remap+".outValue", add+".input1")
        cmds.connectAttr( mainGrp+".offset", add+".input2")
        cmds.connectAttr( add+".output", clamp+".inputR")
        cmds.setAttr    ( clamp+".maxR", 1)
        cmds.connectAttr( nurbsP+".worldSpace[0]", pointToSur+".inputSurface")
        cmds.connectAttr( clamp+".outputR", pointToSur+".parameterU")
        cmds.setAttr    ( pointToSur+".parameterV", 0.5)
        cmds.setAttr    ( pointToSur+".turnOnPercentage", True)
        cmds.connectAttr( pointToSur+".normalizedNormal", aim+".worldUpVector")
        cmds.connectAttr( pointToSur+".normalizedTangentU", aim+".target[0].targetTranslate")
        cmds.connectAttr( pointToSur+".position", grpName+".translate")
        cmds.connectAttr( aim+".constraintRotate", grpName+".rotate")
        cmds.connectAttr( mainGrp+".globalScale", grpName+".scaleX")
        cmds.connectAttr( mainGrp+".globalScale", grpName+".scaleY")
        cmds.connectAttr( mainGrp+".globalScale", grpName+".scaleZ")
        #Creates the joint and places then into the group created above
        name = cmds.joint(n=namePrefix+"driveJnt"+num, rad = radi)
        driveJntParent = cmds.parent(name, grpName)
    
    #Initializing an empty list to hold all the joints that will be controlling the ribbon  
    ctrlJntList = []
    #This for loop loops for how many control joints the user has inputted
    for i in range(numOfCtrl):
        jntName = cmds.joint(n   = namePrefix+"CtrlJnt"+str(i+1), 
                             p   = [-w/2+i*(w/(numOfCtrl-1)),0,0], 
                             rad = 1)
        ctrlJntList.append(jntName)
        cmds.parent(jntName, ctrlGrp)
        
        #Checks the amount of control joints
        #If user wants all joints to not be isolated (Default) and there is enough joints, it will parent the second joint to the first and the second last to the last
        if not isolated and numOfCtrl > 4:
            if i==1:
                cmds.parent(jntName, namePrefix+"CtrlJnt1")
            elif i==numOfCtrl-1:
                cmds.parent(namePrefix+"CtrlJnt"+str(i), jntName)

    #Lastly it selects the list of control joints and uses a skinCluster to bind the ribbon and joints
    cmds.select(ctrlJntList)
    cmds.skinCluster(ctrlJntList, nurbsP)
#TEST EXAMPLE
#Creates a ribbon with a width of 20, adding leftArm infront of everything created, 
#19 driven joints, 7 control joints, and one bonus joint
#build(w = 20, namePrefix = "leftArm", numOfJnt = 5, numOfCtrl = 3, bonusJoints = 0)