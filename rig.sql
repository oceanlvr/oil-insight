select r.us_publishdate,r.trajectory,sum(r.rigcountvalue)
from rig_count r
where r.basin='Permian' and
      r.drillfor='Oil' and
      r.location='Land'
group by r.us_publishdate, r.trajectory
order by r.us_publishdate asc