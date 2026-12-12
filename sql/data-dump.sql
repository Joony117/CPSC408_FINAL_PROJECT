-- MySQL dump 10.13  Distrib 8.0.46, for Linux (x86_64)
--
-- Host: localhost    Database: minecraft_server_management
-- ------------------------------------------------------
-- Server version	8.0.46-0ubuntu0.24.04.5

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `Crash_Report`
--

DROP TABLE IF EXISTS `Crash_Report`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `Crash_Report` (
  `Crash_ID` int unsigned NOT NULL AUTO_INCREMENT,
  `Crash_Time` datetime NOT NULL,
  `Description` text NOT NULL,
  `Server_ID` int unsigned NOT NULL,
  `Mod_ID` int unsigned DEFAULT NULL,
  PRIMARY KEY (`Crash_ID`),
  KEY `idx_Crash_Report_Server_ID_Crash_Time` (`Server_ID`,`Crash_Time`),
  KEY `fk_Crash_Report_Mod_ID` (`Mod_ID`),
  CONSTRAINT `fk_Crash_Report_Mod_ID` FOREIGN KEY (`Mod_ID`) REFERENCES `Mod` (`Mod_ID`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `fk_Crash_Report_Server_ID` FOREIGN KEY (`Server_ID`) REFERENCES `Server` (`Server_ID`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `Crash_Report`
--

LOCK TABLES `Crash_Report` WRITE;
/*!40000 ALTER TABLE `Crash_Report` DISABLE KEYS */;
INSERT INTO `Crash_Report` VALUES (1,'2026-11-28 11:00:00','Server stopped while opening a map.',1,1),(2,'2026-11-28 14:30:00','Map screen froze after a player joined.',2,1),(3,'2026-11-29 08:30:00','Server stopped during startup. Cause unknown.',3,NULL);
/*!40000 ALTER TABLE `Crash_Report` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `Mod`
--

DROP TABLE IF EXISTS `Mod`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `Mod` (
  `Mod_ID` int unsigned NOT NULL AUTO_INCREMENT,
  `Mod_Name` varchar(100) NOT NULL,
  `Author` varchar(100) NOT NULL,
  `Is_Deleted` tinyint(1) NOT NULL DEFAULT '0',
  PRIMARY KEY (`Mod_ID`),
  UNIQUE KEY `uq_Mod_Mod_Name_Author` (`Mod_Name`,`Author`),
  CONSTRAINT `chk_Mod_Is_Deleted` CHECK ((`Is_Deleted` in (false,true)))
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `Mod`
--

LOCK TABLES `Mod` WRITE;
/*!40000 ALTER TABLE `Mod` DISABLE KEYS */;
INSERT INTO `Mod` VALUES (1,'Trail Map','Pine Studio',0),(2,'Farm Crates','Acorn Team',0),(3,'Copper Gears','Forge Finch',0);
/*!40000 ALTER TABLE `Mod` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ModPack`
--

DROP TABLE IF EXISTS `ModPack`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ModPack` (
  `ModPack_ID` int unsigned NOT NULL AUTO_INCREMENT,
  `Pack_Name` varchar(100) NOT NULL,
  `Pack_Version` varchar(50) NOT NULL,
  `MC_Version` varchar(50) NOT NULL,
  `Is_Deleted` tinyint(1) NOT NULL DEFAULT '0',
  PRIMARY KEY (`ModPack_ID`),
  UNIQUE KEY `uq_ModPack_Pack_Name_Pack_Version` (`Pack_Name`,`Pack_Version`),
  CONSTRAINT `chk_ModPack_Is_Deleted` CHECK ((`Is_Deleted` in (false,true)))
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ModPack`
--

LOCK TABLES `ModPack` WRITE;
/*!40000 ALTER TABLE `ModPack` DISABLE KEYS */;
INSERT INTO `ModPack` VALUES (1,'Birch Valley','1.0','1.21.1',0),(2,'Birch Valley','1.1','1.21.1',0),(3,'Copper Works','1.0','1.21.1',0);
/*!40000 ALTER TABLE `ModPack` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ModPack_Mod`
--

DROP TABLE IF EXISTS `ModPack_Mod`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ModPack_Mod` (
  `ModPack_ID` int unsigned NOT NULL,
  `Mod_ID` int unsigned NOT NULL,
  `Mod_Version` varchar(50) NOT NULL,
  PRIMARY KEY (`ModPack_ID`,`Mod_ID`),
  KEY `fk_ModPack_Mod_Mod_ID` (`Mod_ID`),
  CONSTRAINT `fk_ModPack_Mod_Mod_ID` FOREIGN KEY (`Mod_ID`) REFERENCES `Mod` (`Mod_ID`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `fk_ModPack_Mod_ModPack_ID` FOREIGN KEY (`ModPack_ID`) REFERENCES `ModPack` (`ModPack_ID`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ModPack_Mod`
--

LOCK TABLES `ModPack_Mod` WRITE;
/*!40000 ALTER TABLE `ModPack_Mod` DISABLE KEYS */;
INSERT INTO `ModPack_Mod` VALUES (1,1,'2.0'),(1,2,'1.0'),(2,1,'2.1'),(2,2,'1.0'),(3,1,'2.1'),(3,3,'3.0');
/*!40000 ALTER TABLE `ModPack_Mod` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `Play_Session`
--

DROP TABLE IF EXISTS `Play_Session`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `Play_Session` (
  `Session_ID` int unsigned NOT NULL AUTO_INCREMENT,
  `Start_Time` datetime NOT NULL,
  `End_Time` datetime DEFAULT NULL,
  `Player_ID` int unsigned NOT NULL,
  `Server_ID` int unsigned NOT NULL,
  PRIMARY KEY (`Session_ID`),
  KEY `idx_Play_Session_Player_ID_Start_Time` (`Player_ID`,`Start_Time`),
  KEY `fk_Play_Session_Server_ID` (`Server_ID`),
  CONSTRAINT `fk_Play_Session_Player_ID` FOREIGN KEY (`Player_ID`) REFERENCES `Player` (`Player_ID`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `fk_Play_Session_Server_ID` FOREIGN KEY (`Server_ID`) REFERENCES `Server` (`Server_ID`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `chk_Play_Session_Times` CHECK (((`End_Time` is null) or (`End_Time` >= `Start_Time`)))
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `Play_Session`
--

LOCK TABLES `Play_Session` WRITE;
/*!40000 ALTER TABLE `Play_Session` DISABLE KEYS */;
INSERT INTO `Play_Session` VALUES (1,'2026-11-28 10:00:00','2026-11-28 11:00:00',1,1),(2,'2026-11-28 14:00:00','2026-11-28 14:30:00',1,2),(3,'2026-11-28 14:05:00','2026-11-28 14:30:00',2,2),(4,'2026-11-29 09:00:00',NULL,3,3);
/*!40000 ALTER TABLE `Play_Session` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `Player`
--

DROP TABLE IF EXISTS `Player`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `Player` (
  `Player_ID` int unsigned NOT NULL AUTO_INCREMENT,
  `UserName` varchar(50) NOT NULL,
  `Join_Date` date NOT NULL,
  `Is_Deleted` tinyint(1) NOT NULL DEFAULT '0',
  PRIMARY KEY (`Player_ID`),
  UNIQUE KEY `uq_Player_UserName` (`UserName`),
  CONSTRAINT `chk_Player_Is_Deleted` CHECK ((`Is_Deleted` in (false,true)))
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `Player`
--

LOCK TABLES `Player` WRITE;
/*!40000 ALTER TABLE `Player` DISABLE KEYS */;
INSERT INTO `Player` VALUES (1,'BirchFox','2026-11-20',0),(2,'MossByte','2026-11-21',0),(3,'RedstoneJay','2026-11-22',0);
/*!40000 ALTER TABLE `Player` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `Server`
--

DROP TABLE IF EXISTS `Server`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `Server` (
  `Server_ID` int unsigned NOT NULL AUTO_INCREMENT,
  `Server_Name` varchar(100) NOT NULL,
  `IP_Address` varchar(45) NOT NULL,
  `Max_Players` int unsigned NOT NULL,
  `Is_Deleted` tinyint(1) NOT NULL DEFAULT '0',
  `ModPack_ID` int unsigned NOT NULL,
  PRIMARY KEY (`Server_ID`),
  KEY `fk_Server_ModPack_ID` (`ModPack_ID`),
  CONSTRAINT `fk_Server_ModPack_ID` FOREIGN KEY (`ModPack_ID`) REFERENCES `ModPack` (`ModPack_ID`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `chk_Server_Is_Deleted` CHECK ((`Is_Deleted` in (false,true))),
  CONSTRAINT `chk_Server_Max_Players` CHECK ((`Max_Players` > 0))
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `Server`
--

LOCK TABLES `Server` WRITE;
/*!40000 ALTER TABLE `Server` DISABLE KEYS */;
INSERT INTO `Server` VALUES (1,'Meadow','192.0.2.10',12,0,1),(2,'Ridge','192.0.2.11',20,0,2),(3,'Foundry','192.0.2.12',8,0,3);
/*!40000 ALTER TABLE `Server` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-12-01 10:45:40
