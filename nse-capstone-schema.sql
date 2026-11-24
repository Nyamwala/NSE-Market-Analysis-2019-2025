-- MySQL dump 10.13  Distrib 8.0.46, for Win64 (x86_64)
--
-- Host: localhost    Database: nse_capstone
-- ------------------------------------------------------
-- Server version	8.0.46

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `nse_annual_market_trends`
--

DROP TABLE IF EXISTS `nse_annual_market_trends`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `nse_annual_market_trends` (
  `Year` bigint DEFAULT NULL,
  `Active_Companies` bigint DEFAULT NULL,
  `Trading_Days` bigint DEFAULT NULL,
  `Total_Turnover_KES` double DEFAULT NULL,
  `Top5_BlueChip_Turnover_Share_Pct` double DEFAULT NULL,
  `Top10_Turnover_Share_Pct` double DEFAULT NULL,
  `Avg_Daily_Market_Return_Pct` double DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `nse_crisis_periods`
--

DROP TABLE IF EXISTS `nse_crisis_periods`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `nse_crisis_periods` (
  `Crisis_Code` text,
  `Crisis_Name` text,
  `Start_Date` text,
  `End_Date` text,
  `Avg_Stock_Return_Pct` double DEFAULT NULL,
  `Median_Stock_Return_Pct` double DEFAULT NULL,
  `Avg_Ulcer_Index` double DEFAULT NULL,
  `Top5_Turnover_Share_Pct` double DEFAULT NULL,
  `Macro_Driver_Summary` text
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `nse_election_playbook`
--

DROP TABLE IF EXISTS `nse_election_playbook`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `nse_election_playbook` (
  `Name` varchar(100) NOT NULL,
  `Sector` varchar(100) DEFAULT NULL,
  `Avg_Daily_Turnover` double DEFAULT NULL,
  `Zero_Vol_Share_Pct` double DEFAULT NULL,
  `Latest_Price_KES` double DEFAULT NULL,
  `Covid20_Ret_Pct` double DEFAULT NULL,
  `Covid20_CAR_Pct` double DEFAULT NULL,
  `Covid20_Ulcer` double DEFAULT NULL,
  `Covid20_Amihud` double DEFAULT NULL,
  `Elec22_Ret_Pct` double DEFAULT NULL,
  `Elec22_CAR_Pct` double DEFAULT NULL,
  `Elec22_Ulcer` double DEFAULT NULL,
  `Elec22_Amihud` double DEFAULT NULL,
  `Macro23_Ret_Pct` double DEFAULT NULL,
  `Macro23_CAR_Pct` double DEFAULT NULL,
  `Macro23_Ulcer` double DEFAULT NULL,
  `Macro23_Amihud` double DEFAULT NULL,
  `GenZ24_Ret_Pct` double DEFAULT NULL,
  `GenZ24_CAR_Pct` double DEFAULT NULL,
  `GenZ24_Ulcer` double DEFAULT NULL,
  `GenZ24_Amihud` double DEFAULT NULL,
  `Avg_Shock_Ret_Pct` double DEFAULT NULL,
  `Avg_Shock_CAR_Pct` double DEFAULT NULL,
  `Avg_Shock_Ulcer` double DEFAULT NULL,
  `Avg_Shock_Amihud` double DEFAULT NULL,
  `Resilience_Score` double DEFAULT NULL,
  `Fragility_Score` double DEFAULT NULL,
  `Playbook_Bucket` varchar(50) DEFAULT NULL,
  PRIMARY KEY (`Name`),
  KEY `idx_playbook_sector` (`Sector`),
  KEY `idx_playbook_bucket` (`Playbook_Bucket`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `nse_master_prices`
--

DROP TABLE IF EXISTS `nse_master_prices`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `nse_master_prices` (
  `Stock_code` varchar(30) DEFAULT NULL,
  `Name` varchar(100) NOT NULL,
  `Sector` varchar(100) DEFAULT NULL,
  `Date` date NOT NULL,
  `Day_Price` double DEFAULT NULL,
  `Previous_Price` double DEFAULT NULL,
  `Price_Change` double DEFAULT NULL,
  `Pct_Change` double DEFAULT NULL,
  `Volume` double DEFAULT NULL,
  `Daily_Turnover` double DEFAULT NULL,
  `Daily_Return` double DEFAULT NULL,
  PRIMARY KEY (`Name`,`Date`),
  KEY `idx_prices_date` (`Date`),
  KEY `idx_prices_sector` (`Sector`),
  CONSTRAINT `fk_prices_playbook` FOREIGN KEY (`Name`) REFERENCES `nse_election_playbook` (`Name`) ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `nse_nasi_benchmark`
--

DROP TABLE IF EXISTS `nse_nasi_benchmark`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `nse_nasi_benchmark` (
  `Date` date NOT NULL,
  `NASI_Close` double DEFAULT NULL,
  `NASI_Indexed_100` double DEFAULT NULL,
  `NASI_Daily_Return` double DEFAULT NULL,
  `Equal_Weighted_Return` double DEFAULT NULL,
  `NASI_Volume` double DEFAULT NULL,
  `Market_Turnover_KES` double DEFAULT NULL,
  `Active_Stocks` bigint DEFAULT NULL,
  PRIMARY KEY (`Date`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `nse_sector_resilience`
--

DROP TABLE IF EXISTS `nse_sector_resilience`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `nse_sector_resilience` (
  `Sector` text,
  `Company_Count` bigint DEFAULT NULL,
  `Avg_Resilience_Score` double DEFAULT NULL,
  `Avg_Fragility_Score` double DEFAULT NULL,
  `Avg_Covid20_Ret_Pct` double DEFAULT NULL,
  `Avg_Elec22_Ret_Pct` double DEFAULT NULL,
  `Avg_Macro23_Ret_Pct` double DEFAULT NULL,
  `Avg_GenZ24_Ret_Pct` double DEFAULT NULL,
  `Avg_Shock_CAR_Pct` double DEFAULT NULL,
  `Avg_Shock_Ulcer` double DEFAULT NULL,
  `Total_Avg_Daily_Turnover_KES` double DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Temporary view structure for view `vw_2027_investment_watchlist`
--

DROP TABLE IF EXISTS `vw_2027_investment_watchlist`;
/*!50001 DROP VIEW IF EXISTS `vw_2027_investment_watchlist`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `vw_2027_investment_watchlist` AS SELECT 
 1 AS `Name`,
 1 AS `Sector`,
 1 AS `Playbook_Bucket`,
 1 AS `Resilience_Score`,
 1 AS `Fragility_Score`,
 1 AS `Latest_Price_KES`,
 1 AS `Avg_Daily_Turnover_KES`,
 1 AS `Zero_Vol_Share_Pct`,
 1 AS `Elec22_Ret_Pct`,
 1 AS `Macro23_Ret_Pct`,
 1 AS `GenZ24_Ret_Pct`,
 1 AS `Avg_Shock_CAR_Pct`,
 1 AS `Avg_Shock_Ulcer`*/;
SET character_set_client = @saved_cs_client;

--
-- Temporary view structure for view `vw_monthly_sector_performance`
--

DROP TABLE IF EXISTS `vw_monthly_sector_performance`;
/*!50001 DROP VIEW IF EXISTS `vw_monthly_sector_performance`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `vw_monthly_sector_performance` AS SELECT 
 1 AS `Year`,
 1 AS `Month`,
 1 AS `Month_Start`,
 1 AS `Sector`,
 1 AS `Active_Stocks`,
 1 AS `Avg_Close_Price_KES`,
 1 AS `Monthly_Turnover_KES`,
 1 AS `Avg_Daily_Return_Pct`*/;
SET character_set_client = @saved_cs_client;

--
-- Temporary view structure for view `vw_sector_shock_scorecard`
--

DROP TABLE IF EXISTS `vw_sector_shock_scorecard`;
/*!50001 DROP VIEW IF EXISTS `vw_sector_shock_scorecard`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `vw_sector_shock_scorecard` AS SELECT 
 1 AS `Sector`,
 1 AS `Company_Count`,
 1 AS `Avg_Resilience_Score`,
 1 AS `Avg_Fragility_Score`,
 1 AS `Avg_Covid20_Ret_Pct`,
 1 AS `Avg_Elec22_Ret_Pct`,
 1 AS `Avg_Macro23_Ret_Pct`,
 1 AS `Avg_GenZ24_Ret_Pct`,
 1 AS `Avg_Shock_CAR_Pct`,
 1 AS `Avg_Shock_Ulcer`,
 1 AS `Total_Avg_Daily_Turnover_KES`,
 1 AS `Resilience_Rank`*/;
SET character_set_client = @saved_cs_client;

--
-- Temporary view structure for view `vw_stock_vs_nasi_benchmark`
--

DROP TABLE IF EXISTS `vw_stock_vs_nasi_benchmark`;
/*!50001 DROP VIEW IF EXISTS `vw_stock_vs_nasi_benchmark`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `vw_stock_vs_nasi_benchmark` AS SELECT 
 1 AS `Date`,
 1 AS `Trade_Year`,
 1 AS `Name`,
 1 AS `Sector`,
 1 AS `Playbook_Bucket`,
 1 AS `Resilience_Score`,
 1 AS `Stock_Close_KES`,
 1 AS `Stock_Indexed_100`,
 1 AS `Stock_Daily_Return_Pct`,
 1 AS `NASI_Close`,
 1 AS `NASI_Indexed_100`,
 1 AS `NASI_Daily_Return_Pct`,
 1 AS `Alpha_Spread_Points`*/;
SET character_set_client = @saved_cs_client;

--
-- Final view structure for view `vw_2027_investment_watchlist`
--

/*!50001 DROP VIEW IF EXISTS `vw_2027_investment_watchlist`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013 DEFINER=`root`@`localhost` SQL SECURITY DEFINER */
/*!50001 VIEW `vw_2027_investment_watchlist` AS select `p`.`Name` AS `Name`,coalesce(`p`.`Sector`,'Unclassified') AS `Sector`,`p`.`Playbook_Bucket` AS `Playbook_Bucket`,round(`p`.`Resilience_Score`,3) AS `Resilience_Score`,round(`p`.`Fragility_Score`,3) AS `Fragility_Score`,round(`p`.`Latest_Price_KES`,2) AS `Latest_Price_KES`,round(`p`.`Avg_Daily_Turnover`,2) AS `Avg_Daily_Turnover_KES`,round(`p`.`Zero_Vol_Share_Pct`,2) AS `Zero_Vol_Share_Pct`,round(`p`.`Elec22_Ret_Pct`,2) AS `Elec22_Ret_Pct`,round(`p`.`Macro23_Ret_Pct`,2) AS `Macro23_Ret_Pct`,round(`p`.`GenZ24_Ret_Pct`,2) AS `GenZ24_Ret_Pct`,round(`p`.`Avg_Shock_CAR_Pct`,2) AS `Avg_Shock_CAR_Pct`,round(`p`.`Avg_Shock_Ulcer`,2) AS `Avg_Shock_Ulcer` from `nse_election_playbook` `p` order by `p`.`Resilience_Score` desc */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;

--
-- Final view structure for view `vw_monthly_sector_performance`
--

/*!50001 DROP VIEW IF EXISTS `vw_monthly_sector_performance`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013 DEFINER=`root`@`localhost` SQL SECURITY DEFINER */
/*!50001 VIEW `vw_monthly_sector_performance` AS select year(`m`.`Date`) AS `Year`,month(`m`.`Date`) AS `Month`,date_format(`m`.`Date`,'%Y-%m-01') AS `Month_Start`,coalesce(`m`.`Sector`,'Unclassified') AS `Sector`,count(distinct `m`.`Name`) AS `Active_Stocks`,round(avg(`m`.`Day_Price`),2) AS `Avg_Close_Price_KES`,round(sum(`m`.`Daily_Turnover`),2) AS `Monthly_Turnover_KES`,round((avg(`m`.`Daily_Return`) * 100),4) AS `Avg_Daily_Return_Pct` from `nse_master_prices` `m` group by year(`m`.`Date`),month(`m`.`Date`),date_format(`m`.`Date`,'%Y-%m-01'),coalesce(`m`.`Sector`,'Unclassified') */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;

--
-- Final view structure for view `vw_sector_shock_scorecard`
--

/*!50001 DROP VIEW IF EXISTS `vw_sector_shock_scorecard`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013 DEFINER=`root`@`localhost` SQL SECURITY DEFINER */
/*!50001 VIEW `vw_sector_shock_scorecard` AS select `s`.`Sector` AS `Sector`,`s`.`Company_Count` AS `Company_Count`,`s`.`Avg_Resilience_Score` AS `Avg_Resilience_Score`,`s`.`Avg_Fragility_Score` AS `Avg_Fragility_Score`,`s`.`Avg_Covid20_Ret_Pct` AS `Avg_Covid20_Ret_Pct`,`s`.`Avg_Elec22_Ret_Pct` AS `Avg_Elec22_Ret_Pct`,`s`.`Avg_Macro23_Ret_Pct` AS `Avg_Macro23_Ret_Pct`,`s`.`Avg_GenZ24_Ret_Pct` AS `Avg_GenZ24_Ret_Pct`,`s`.`Avg_Shock_CAR_Pct` AS `Avg_Shock_CAR_Pct`,`s`.`Avg_Shock_Ulcer` AS `Avg_Shock_Ulcer`,`s`.`Total_Avg_Daily_Turnover_KES` AS `Total_Avg_Daily_Turnover_KES`,rank() OVER (ORDER BY `s`.`Avg_Resilience_Score` desc )  AS `Resilience_Rank` from `nse_sector_resilience` `s` */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;

--
-- Final view structure for view `vw_stock_vs_nasi_benchmark`
--

/*!50001 DROP VIEW IF EXISTS `vw_stock_vs_nasi_benchmark`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50013 DEFINER=`root`@`localhost` SQL SECURITY DEFINER */
/*!50001 VIEW `vw_stock_vs_nasi_benchmark` AS with `valid_prices` as (select `nse_master_prices`.`Date` AS `Date`,`nse_master_prices`.`Name` AS `Name`,`nse_master_prices`.`Sector` AS `Sector`,`nse_master_prices`.`Day_Price` AS `Day_Price`,`nse_master_prices`.`Daily_Return` AS `Daily_Return`,`nse_master_prices`.`Daily_Turnover` AS `Daily_Turnover` from `nse_master_prices` where ((coalesce(`nse_master_prices`.`Sector`,'') <> 'Indices') and (`nse_master_prices`.`Day_Price` > 0))), `stock_base` as (select `valid_prices`.`Date` AS `Date`,`valid_prices`.`Name` AS `Name`,`valid_prices`.`Sector` AS `Sector`,`valid_prices`.`Day_Price` AS `Day_Price`,`valid_prices`.`Daily_Return` AS `Daily_Return`,`valid_prices`.`Daily_Turnover` AS `Daily_Turnover`,first_value(`valid_prices`.`Day_Price`) OVER (PARTITION BY `valid_prices`.`Name` ORDER BY `valid_prices`.`Date` )  AS `Base_Price` from `valid_prices`) select `s`.`Date` AS `Date`,year(`s`.`Date`) AS `Trade_Year`,`s`.`Name` AS `Name`,coalesce(`p`.`Sector`,`s`.`Sector`,'Unclassified') AS `Sector`,coalesce(`p`.`Playbook_Bucket`,'Unclassified') AS `Playbook_Bucket`,round(coalesce(`p`.`Resilience_Score`,0),3) AS `Resilience_Score`,round(`s`.`Day_Price`,2) AS `Stock_Close_KES`,round(((`s`.`Day_Price` / nullif(`s`.`Base_Price`,0)) * 100),2) AS `Stock_Indexed_100`,round((`s`.`Daily_Return` * 100),3) AS `Stock_Daily_Return_Pct`,round(`n`.`NASI_Close`,2) AS `NASI_Close`,round(`n`.`NASI_Indexed_100`,2) AS `NASI_Indexed_100`,round((`n`.`NASI_Daily_Return` * 100),3) AS `NASI_Daily_Return_Pct`,round((((`s`.`Day_Price` / nullif(`s`.`Base_Price`,0)) * 100) - `n`.`NASI_Indexed_100`),2) AS `Alpha_Spread_Points` from ((`stock_base` `s` join `nse_nasi_benchmark` `n` on((`s`.`Date` = `n`.`Date`))) left join `nse_election_playbook` `p` on((`s`.`Name` = `p`.`Name`))) */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-11-24  9:43:23
